#!/usr/bin/env python3
"""Stop hook for Claude Code, Antigravity and Codex.

Runs ruff on the .py files changed since its last pass, and the repo's test
command if ``pyproject.toml`` sets one. Any changed file, not only .py,
triggers the test command::

    [tool.agent-hooks]
    done_test_command = "uv run pytest -q"

A failure goes back to the agent up to 3 times. After that the user is told
what still fails. Files stay in the set until a run passes. The first run
compares with ``origin/main``.
"""

from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hook_io  # noqa: E402

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10 and older
    tomllib = None

MAX_ATTEMPTS = 3
TEST_TIMEOUT = 1800
STATE_NAME = "agent-done-check.json"
BASE_REFS = ("origin/main", "origin/HEAD", "main", "HEAD")


def load_state(path: Path) -> dict:
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return state if isinstance(state, dict) else {}


def find_base(root: Path, state: dict) -> str | None:
    """Return what to compare with: the last pass, else the main branch."""
    passed = state.get("passed_tree")
    if passed and hook_io.run_git(root, "cat-file", "-e", passed) is not None:
        return passed
    for ref in BASE_REFS:
        base = hook_io.run_git(root, "merge-base", ref, "HEAD")
        if base:
            return base
    return None


def list_changed_files(root: Path, base: str, tree: str) -> list[str]:
    output = hook_io.run_git(
        root,
        "-c",
        "core.quotePath=false",
        "diff",
        "--name-only",
        "--diff-filter=ACMR",
        base,
        tree,
    )
    return [n for n in (output or "").splitlines() if (root / n).is_file()]


def read_test_command(root: Path) -> str | None:
    """Return the repo's done_test_command, if it sets one."""
    if tomllib is None:
        return None
    try:
        with (root / "pyproject.toml").open("rb") as handle:
            config = tomllib.load(handle)
    except (OSError, ValueError):
        return None
    command = config.get("tool", {}).get("agent-hooks", {})
    return command.get("done_test_command") or None


def has_test_command_setting(root: Path) -> bool:
    """Return True if pyproject.toml mentions done_test_command."""
    try:
        text = (root / "pyproject.toml").read_text(encoding="utf-8")
    except OSError:
        return False
    return "done_test_command" in text


def kill_tree(process: subprocess.Popen) -> None:
    """Kill a process and everything it started."""
    if os.name == "nt":
        subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(process.pid)],
            capture_output=True,
        )
    else:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass


def run_command(command: str | list[str], root: Path) -> tuple[int, str]:
    """Return the exit code and output of a check.

    Raises:
        subprocess.TimeoutExpired: The check ran past TEST_TIMEOUT. Its
            whole process tree is killed first, or a hung test would keep
            the output pipes open.
    """
    process = subprocess.Popen(
        command,
        shell=isinstance(command, str),
        cwd=root,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        start_new_session=os.name != "nt",
    )
    try:
        output, _ = process.communicate(timeout=TEST_TIMEOUT)
    except subprocess.TimeoutExpired:
        kill_tree(process)
        process.communicate()
        raise
    return process.returncode, output


def run_checks(
    root: Path, files: list[str], skipped: list[str] | None = None
) -> list[str]:
    """Return one report per failing check.

    Args:
        root: The repo root.
        files: The changed .py files.
        skipped: If given, gets one line per check that could not run.
    """
    problems = []
    notes = skipped if skipped is not None else []
    py_files = [name for name in files if name.endswith(".py")]
    ruff = hook_io.find_ruff(root)
    checks = []
    if py_files and ruff:
        checks = [
            [*ruff, "check", "--force-exclude", *py_files],
            [*ruff, "format", "--check", "--force-exclude", *py_files],
        ]
    elif py_files:
        notes.append("ruff not found, so lint and format were skipped")
    if tomllib is None and has_test_command_setting(root):
        notes.append(
            "Python 3.11+ is needed to read done_test_command, "
            "so tests were skipped"
        )
    test_command = read_test_command(root)
    if test_command:
        checks.append(test_command)
    for command in checks:
        is_shell = isinstance(command, str)
        label = command if is_shell else " ".join(command)
        try:
            returncode, output = run_command(command, root)
        except subprocess.TimeoutExpired:
            problems.append(f"$ {label}\nTimed out after {TEST_TIMEOUT} s.")
            continue
        except OSError as error:
            notes.append(
                f"`{label}` could not start ({error}), so it was skipped"
            )
            continue
        # A ruff exit of 2 or more is a setup error, not a finding.
        failed = returncode != 0 if is_shell else returncode == 1
        if not is_shell and returncode >= 2:
            notes.append(
                f"`{label}` hit a ruff setup error, so it was skipped"
            )
        if failed:
            problems.append(f"$ {label}\n{output.strip()[-3000:]}")
    return problems


def main(argv: list[str]) -> int:
    payload = hook_io.read_payload()
    if not payload:
        return 0
    is_agy = "executionNum" in payload or "terminationReason" in payload
    if is_agy and payload.get("terminationReason") not in (
        None,
        "NO_TOOL_CALL",
        "TERMINAL_STEP_TYPE",
    ):
        return 0  # The user cancelled, or the run hit an error or a limit.
    cwd = payload.get("cwd") or (payload.get("workspacePaths") or [None])[0]
    root = hook_io.find_repo_root(Path(str(cwd or Path.cwd())))
    if root is None:
        return 0
    # Let the implementing agent run the independent CLI outside the
    # hook timeout. A reviewer must never trigger a review of itself.
    if not payload.get("continuationActive" if is_agy else "stop_hook_active"):
        import experiment_gate

        if reason := experiment_gate.stop_reason(root):
            decision = "continue" if is_agy else "block"
            print(json.dumps({"decision": decision, "reason": reason}))
            return 0
    state_path = hook_io.find_git_path(root, STATE_NAME)
    tree = hook_io.snapshot_tree(root)
    if state_path is None or tree is None:
        return 0
    state = load_state(state_path)
    base = find_base(root, state)
    if base is None:
        return 0

    continuing = bool(
        payload.get("continuationActive" if is_agy else "stop_hook_active")
    )
    attempts = state.get("attempts", 0) if continuing else 0
    files = list_changed_files(root, base, tree)
    skipped: list[str] = []
    problems = run_checks(root, files, skipped) if files else []
    if not problems:
        state_path.write_text(json.dumps({"passed_tree": tree}))
        if skipped:
            warning = "Checks skipped: " + "; ".join(skipped)
            print(json.dumps({"systemMessage": warning}))
        return 0

    attempts += 1
    report = "\n\n".join(problems)
    give_up = attempts > MAX_ATTEMPTS
    # Antigravity has no way to message the user, so it gets one more turn
    # to pass the failure on, and nothing after that.
    if give_up and is_agy and attempts == MAX_ATTEMPTS + 1:
        reason = f"Stop fixing. Tell the user these checks fail:\n\n{report}"
        print(json.dumps({"decision": "continue", "reason": reason}))
    elif give_up and not is_agy:
        message = f"Checks still fail after {MAX_ATTEMPTS} tries:\n\n{report}"
        print(json.dumps({"systemMessage": message}))
    elif not give_up:
        reason = (
            f"Checks fail on the files you changed (try {attempts} of "
            f"{MAX_ATTEMPTS}). Fix them:\n\n{report}"
        )
        decision = "continue" if is_agy else "block"
        print(json.dumps({"decision": decision, "reason": reason}))
    kept = {"passed_tree": state.get("passed_tree")}
    if not give_up or (is_agy and attempts == MAX_ATTEMPTS + 1):
        kept["attempts"] = attempts
    state_path.write_text(json.dumps(kept))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
