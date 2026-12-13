"""Helpers shared by the agent hooks in this folder."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

MAX_UNTRACKED_BYTES = 5 * 1024 * 1024


def read_payload() -> dict:
    """Return the hook's stdin JSON, or an empty dict if it is unusable."""
    # Agents send UTF-8, which Windows would otherwise read as cp1252.
    stream = getattr(sys.stdin, "buffer", sys.stdin)
    try:
        raw = stream.read()
        payload = json.loads(
            raw.decode("utf-8") if isinstance(raw, bytes) else raw
        )
    except ValueError:
        return {}
    return payload if isinstance(payload, dict) else {}


def decode_quoted(value: str) -> str:
    """Return value without the JSON quoting Antigravity may wrap it in.

    Args:
        value: A tool argument as the hook received it.

    Returns:
        The decoded string, or value unchanged if it is not wholly quoted.
    """
    if not value.startswith('"'):
        return value
    try:
        decoded = json.loads(value)
    except ValueError:
        return value
    return decoded if isinstance(decoded, str) else value


def run_git(
    cwd: Path, *args: str, env: dict[str, str] | None = None
) -> str | None:
    """Return the stripped output of a git command, or None if it fails."""
    try:
        result = subprocess.run(
            ["git", "-C", str(cwd), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
        )
    except OSError:
        return None
    return result.stdout.strip() if result.returncode == 0 else None


def find_repo_root(cwd: Path) -> Path | None:
    """Return the top folder of the git work tree holding cwd."""
    if not cwd.is_dir():
        return None
    root = run_git(cwd, "rev-parse", "--show-toplevel")
    return Path(root) if root else None


def find_git_path(root: Path, name: str) -> Path | None:
    """Return where a file called name lives in this work tree's git dir."""
    path = run_git(root, "rev-parse", "--git-path", name)
    return root / path if path else None


def snapshot_tree(root: Path) -> str | None:
    """Return the git tree id of the work tree, untracked files included.

    Committing does not change it, but editing a file does. Ignored files
    and large untracked ones, such as checkpoints, are left out so they are
    not copied into the git dir. The real index is not touched.
    """
    index = find_git_path(root, "index")
    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp) / "index"
        if index is not None and index.is_file():
            # Keeps git's file timestamps, so unchanged files are not read.
            shutil.copy2(index, scratch)
        env = {**os.environ, "GIT_INDEX_FILE": str(scratch)}
        skips = [
            f":(exclude,literal){name}"
            for name in find_large_untracked(root, env)
        ]
        if run_git(root, "add", "--all", "--", ".", *skips, env=env) is None:
            return None
        return run_git(root, "write-tree", env=env)


def find_large_untracked(root: Path, env: dict[str, str]) -> list[str]:
    """Return the untracked files over MAX_UNTRACKED_BYTES."""
    listed = run_git(
        root, "ls-files", "--others", "--exclude-standard", "-z", env=env
    )
    return [
        name
        for name in (listed or "").split("\0")
        if name
        and (root / name).is_file()
        and (root / name).stat().st_size > MAX_UNTRACKED_BYTES
    ]


def find_ruff(root: Path) -> list[str] | None:
    """Return the command that runs ruff, without installing anything."""
    if shutil.which("ruff"):
        return ["ruff"]
    for relative in (".venv/Scripts/ruff.exe", ".venv/bin/ruff"):
        if (root / relative).is_file():
            return [str(root / relative)]
    if shutil.which("uv") and (root / "pyproject.toml").is_file():
        return ["uv", "run", "--no-sync", "ruff"]
    return None
