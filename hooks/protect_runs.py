#!/usr/bin/env python3
"""PreToolUse hook: ask the user before an expensive run.

Asks for a command with ``--real``, and for ``sbatch --array`` with more
than 10 tasks.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import approval  # noqa: E402
import hook_io  # noqa: E402
import pre_shell  # noqa: E402

MAX_ARRAY_TASKS = 10
# Commands that only read or print their arguments.
TEXT_COMMANDS = (
    "cat",
    "echo",
    "findstr",
    "get-content",
    "git",
    "grep",
    "head",
    "ls",
    "printf",
    "rg",
    "select-string",
    "tail",
    "write-host",
    "write-output",
)
RANGE_RE = re.compile(r"^(\d+)(?:-(\d+)(?::(\d+))?)?$")


def count_tasks(spec: str) -> int:
    """Return how many tasks an ``--array`` value such as 0-20:2%4 has."""
    total = 0
    for item in spec.split("%")[0].split(","):
        match = RANGE_RE.match(item.strip())
        if not match:
            # An unknown form, such as a variable, counts as large.
            return MAX_ARRAY_TASKS + 1
        first = int(match[1])
        last = int(match[2]) if match[2] else first
        total += len(range(first, last + 1, int(match[3] or 1)))
    return total


def find_array_spec(words: list[str]) -> str | None:
    """Return the value of sbatch's array option, if it has one."""
    for index, word in enumerate(words):
        if word.startswith("--array="):
            return word.partition("=")[2]
        if word in ("--array", "-a") and index + 1 < len(words):
            return words[index + 1]
        if re.match(r"-a\d", word):
            return word[2:]
    return None


def check_segment(segment: str) -> str | None:
    """Return why one command needs the user's approval, or None."""
    command = pre_shell.PREFIX_RE.sub("", segment, count=1)
    words = [w.strip("\"'") for w in pre_shell.WORD_RE.findall(command)]
    if not words:
        return None
    verb = Path(words[0]).name.lower().removesuffix(".exe")
    if verb in TEXT_COMMANDS:
        return None
    if "--real" in words[1:]:
        return "This is a --real run, which needs the user's approval."
    if verb == "sbatch":
        spec = find_array_spec(words)
        if spec is not None and count_tasks(spec) > MAX_ARRAY_TASKS:
            return (
                f"This job array ({spec}) has more than {MAX_ARRAY_TASKS} "
                "tasks, which needs the user's approval."
            )
    return None


def main(argv: list[str]) -> int:
    payload = hook_io.read_payload()
    if not payload:
        return 0
    call = approval.read_tool_call(payload, argv)
    if not call.command:
        return 0
    for segments in pre_shell.parse_commands(call.command, call.dialect):
        for segment in segments:
            reason = check_segment(segment)
            if reason:
                approval.ask(call, reason, "runs")
                return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
