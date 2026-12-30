"""Guard registered experiments without starting reviewers in a hook."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

import hook_io

LAUNCHER = (
    Path(__file__).resolve().parents[1]
    / "skills/review-experiment/scripts/review.py"
)


def _read(path: Path) -> dict:
    """Ignore incomplete records while the launcher writes them."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _registrations(root: Path) -> Iterator[Path]:
    """Yield registrations from this branch and worktree only."""
    if os.environ.get("EXPERIMENT_REVIEW_CHILD") == "1":
        return
    directory = hook_io.find_git_path(root, "experiment-reviews")
    if not directory or not directory.is_dir():
        return
    branch = hook_io.run_git(root, "branch", "--show-current")
    if branch:
        for path in sorted(directory.glob("*/registration.json")):
            data = _read(path)
            if (
                data.get("branch") == branch
                and data.get("experiment") == path.parent.name
            ):
                yield path


def _mtime(path: Path) -> int:
    """Return zero for an absent marker."""
    try:
        return path.stat().st_mtime_ns
    except OSError:
        return 0


def _latest_marker(root: Path, name: str) -> int:
    """Look only at final run manifests and the experiment's status cell."""
    experiments = root / "experiments"
    results = experiments / name / "results"
    latest = _mtime(results / "run.json")
    for path in (results / "full").glob("*/run.json"):
        latest = max(latest, _mtime(path))
    index = experiments / "README.md"
    if _mtime(index) > latest:
        row = (
            rf"^\s*\|[^|]*\|\s*`?{re.escape(name)}`?\s*"
            r"\|\s*Completed\s*\|"
        )
        if re.search(row, index.read_text(encoding="utf-8"), re.MULTILINE):
            return _mtime(index)
    return latest


def stop_reason(root: Path) -> str | None:
    """Prompt once per new result, including after a prior failed review.

    Args:
        root: Git worktree root.

    Returns:
        A prompt to run the review loop, or None if no review is due.
    """
    for registration in _registrations(root):
        directory = registration.parent
        marker = _latest_marker(root, directory.name)
        stage = "post-run"
        if marker <= _mtime(registration):
            dev = root / "experiments" / directory.name / "results" / "dev"
            marker = max(
                (_mtime(p) for p in dev.glob("*/run.json")), default=0
            )
            if marker <= _mtime(registration):
                continue
            stage = "pre-run"
        if not any(
            _mtime(path) >= marker and _read(path).get("stage") == stage
            for path in directory.glob("*/attempt.json")
        ):
            return (
                f"Run the review loop for {stage} {directory.name} "
                "(review-experiment skill, Review loop) and report the "
                "outcome to the user. If a loop is already running, wait "
                "for it and start no other review. Without the Workflow "
                f'tool, run python "{LAUNCHER}" {stage} {directory.name} '
                "and follow the skill's loop rules."
            )
    return None


def _check(root: Path, name: str, stage: str) -> str | None:
    """Block the action unless the local receipt check succeeds."""
    try:
        result = subprocess.run(
            [sys.executable, str(LAUNCHER), "check", name, "--stage", stage],
            cwd=root,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=6,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"Could not verify {stage} review for {name}. {exc}"
    if result.returncode:
        return (
            result.stderr.strip()
            or result.stdout.strip()
            or f"Missing valid {stage} review for {name}."
        )
    return None


def pr_reason(root: Path) -> str | None:
    """Require post-run approval before opening a PR.

    Args:
        root: Git worktree root.

    Returns:
        The first unsuccessful receipt check's reason or None.
    """
    for path in _registrations(root):
        if reason := _check(root, path.parent.name, "post-run"):
            return reason
    return None


def _launches(segment: str, name: str) -> bool:
    """Match an explicit experiment name in a single launch command."""
    from pre_shell import PREFIX_RE, WORD_RE

    words = [
        word.strip("\"'").replace("\\", "/")
        for word in WORD_RE.findall(PREFIX_RE.sub("", segment))
    ]
    if not words or {"--dev", "--render-only"}.intersection(words):
        return False
    executable = Path(words[0]).name.lower().removesuffix(".exe")
    if executable == "sbatch" and "--real" not in words:
        # The documented single-run Slurm wrapper defaults to dev.
        if words[-1].endswith(f"cli/{name}/run.sh") and not any(
            w.startswith(("--array", "-a")) for w in words
        ):
            return False
    if executable != "sbatch":
        if "--real" not in words:
            return False
        if not (
            re.fullmatch(r"python[\d.]*|py|bash|sh|uv", executable)
            or executable.endswith((".sh", ".py", ".ps1"))
        ):
            return False
    if any(Path(word).name.startswith("download") for word in words):
        return False
    return any(name in word.split("=", 1)[-1].split("/") for word in words)


def launch_reason(root: Path, command: str) -> str | None:
    """Require pre-run approval for registered real runs and submissions.

    Args:
        root: Git worktree root.
        command: Shell input, possibly containing several commands.

    Returns:
        The first unsuccessful receipt check's reason or None.
    """
    if "--real" not in command and "sbatch" not in command.lower():
        return None
    for path in _registrations(root):
        from pre_shell import parse_commands

        name = path.parent.name
        if any(
            _launches(segment, name)
            for reading in parse_commands(command)
            for segment in reading
        ):
            if reason := _check(root, name, "pre-run"):
                return reason
    return None
