#!/usr/bin/env python3
"""TaskCompleted hook for Claude Code.

Runs the same checks as done_check.py (ruff on the changed .py files, plus the
repo's ``done_test_command``, which any changed file triggers) when a task is
marked complete. A failure exits with code 2, which blocks completion and
sends the report back to the agent. Exit code 1 would not block. A check that
could not run (no ruff, Python older than 3.11, a command that failed to
start) is noted on stderr and does not block. Unlike done_check.py it never
writes the pass state, so the Stop hook still sees every change.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import done_check  # noqa: E402
import hook_io  # noqa: E402


def main() -> int:
    """Return 2 with a report on stderr if a check fails, else 0."""
    payload = hook_io.read_payload()
    if not payload:
        return 0
    root = hook_io.find_repo_root(Path(str(payload.get("cwd") or Path.cwd())))
    if root is None:
        return 0
    state_path = hook_io.find_git_path(root, done_check.STATE_NAME)
    tree = hook_io.snapshot_tree(root)
    if state_path is None or tree is None:
        return 0
    base = done_check.find_base(root, done_check.load_state(state_path))
    if base is None:
        return 0
    files = done_check.list_changed_files(root, base, tree)
    skipped: list[str] = []
    problems = done_check.run_checks(root, files, skipped) if files else []
    if not problems:
        if skipped:
            print("Checks skipped: " + "; ".join(skipped), file=sys.stderr)
        return 0
    report = "\n\n".join(problems)
    print(
        f"Checks fail on the files you changed. Fix them:\n\n{report}",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
