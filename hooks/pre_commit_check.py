#!/usr/bin/env python3
"""PreToolUse hook for Antigravity and Claude Code.

Runs `ruff check` and `ruff format --check` before `git commit` in Python
repos. Blocks the commit with ruff diagnostics when violations exist; skips
cleanly in non-Python repos or when ruff is unavailable.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

COMMIT_RE = re.compile(r"\bgit\s+(?:-\S+\s+(?:\S+\s+)?)*commit\b")
FORMAT_DIRS = ("src", "scripts", "tests", "cli", "experiments")


def ruff_prefix(cwd: Path) -> list[str] | None:
    if shutil.which("ruff"):
        return ["ruff"]
    if shutil.which("uv") and (cwd / "pyproject.toml").is_file():
        return ["uv", "run", "ruff"]
    return None


def is_python_repo(cwd: Path) -> bool:
    markers = (
        "pyproject.toml",
        "ruff.toml",
        ".ruff.toml",
        "setup.py",
        "setup.cfg",
    )
    if any((cwd / m).is_file() for m in markers):
        return True
    return any(cwd.glob("*.py"))


def extract_command(payload: dict) -> tuple[bool, str, Path]:
    cwd_raw = payload.get("cwd")
    cwd = Path(cwd_raw) if cwd_raw else Path.cwd()

    if "toolCall" in payload:
        args = (payload.get("toolCall") or {}).get("args") or {}
        return True, str(args.get("CommandLine", "")), cwd

    tool_input = payload.get("tool_input") or {}
    return False, str(tool_input.get("command", "")), cwd


def main() -> int:
    raw = sys.stdin.read().strip()
    if not raw:
        return 0
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return 0
    if not isinstance(payload, dict):
        return 0

    is_agy, command, cwd = extract_command(payload)
    if not COMMIT_RE.search(command):
        return 0

    if not cwd.is_dir() or not is_python_repo(cwd):
        return 0

    # Skip if the repo already enables .githooks/ via core.hooksPath.
    try:
        hp = subprocess.run(
            ["git", "config", "--get", "core.hooksPath"],
            cwd=str(cwd),
            capture_output=True,
            text=True,
        )
        if hp.returncode == 0 and hp.stdout.strip():
            return 0
    except OSError:
        pass

    ruff = ruff_prefix(cwd)
    if ruff is None:
        return 0

    dirs = [d for d in FORMAT_DIRS if (cwd / d).is_dir()]
    format_targets = dirs if dirs else ["."]
    checks = [[*ruff, "check"], [*ruff, "format", "--check", *format_targets]]

    failures: list[str] = []
    for cmd in checks:
        try:
            res = subprocess.run(
                cmd, cwd=str(cwd), capture_output=True, text=True
            )
        except OSError:
            return 0
        if res.returncode == 1:
            output = (res.stdout + res.stderr).strip()
            failures.append(f"$ {' '.join(cmd)}\n{output}")
        elif res.returncode != 0:
            # 2+ = ruff config/env error; don't block commits on broken tool
            # env
            continue

    if not failures:
        return 0

    msg = (
        "Commit blocked: fix these ruff errors, then commit again.\n\n"
        + "\n\n".join(failures)
    )
    if is_agy:
        print(json.dumps({"decision": "deny", "reason": msg}))
        return 0

    print(msg, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
