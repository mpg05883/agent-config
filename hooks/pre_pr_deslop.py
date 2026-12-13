#!/usr/bin/env python3
"""Autonomous deny-once PreToolUse hook for Antigravity and Claude Code.

On the first PR-creating call in a session+cwd, denies it and instructs the
agent to run `deslop/SKILL.md` on the branch diff, then retry. A PR-creating
call is `gh pr create`, `gh_pr.py create`, or a `create_pull_request` MCP
tool. Later PR calls in the same session+cwd pass through untouched, as does
everything else.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

DESLOP_SKILL_PATH = str(
    Path(__file__).resolve().parent.parent / "skills" / "deslop" / "SKILL.md"
)
REASON = (
    "Pre-PR deslop gate (autonomous): before opening a PR, read "
    f"{DESLOP_SKILL_PATH} and run it on the current branch diff (clean AI "
    "slop, preserve behavior, and re-verify tests). Once done, retry "
    "the same call."
)

# Matches a command segment whose executable is `gh pr create` (with optional
# leading env assignments or PowerShell call operator `&`).
SEGMENT_PR_RE = re.compile(
    r"^\s*(?:&\s+)?(?:[A-Za-z_][A-Za-z0-9_]*=\S+\s+)*(?:gh(?:\.exe)?)\s+pr\s+create(?:\s|$)",
    re.IGNORECASE,
)

# Matches Python running the gh-pr skill's `gh_pr.py create`.
SEGMENT_SCRIPT_RE = re.compile(
    r"^\s*(?:&\s+)?(?:[A-Za-z_][A-Za-z0-9_]*=\S+\s+)*"
    r"(?:uv\s+run\s+(?:--\S+\s+)*)?"
    r"(?:(?:\"[^\"]*|'[^']*|\S*)(?:python[\d.]*|py)(?:\.exe)?[\"']?\s+"
    r"(?:-\S+\s+)*)?"
    r"(?:\"[^\"]*gh_pr\.py\"|'[^']*gh_pr\.py'|\S*gh_pr\.py)\s+"
    r"(?:--repo(?:=|\s+)\S+\s+)?create(?:\s|$)",
    re.IGNORECASE,
)


def split_unquoted_segments(cmd: str) -> list[str]:
    """Split a shell command on ;, &&, ||, |, and newlines outside quotes."""
    segments: list[str] = []
    buf: list[str] = []
    quote: str | None = None
    i = 0
    n = len(cmd)
    while i < n:
        ch = cmd[i]
        if quote is not None:
            buf.append(ch)
            if ch == "\\" and quote == '"' and i + 1 < n:
                buf.append(cmd[i + 1])
                i += 2
                continue
            if ch == quote:
                quote = None
            i += 1
            continue
        if ch in ("'", '"'):
            quote = ch
            buf.append(ch)
            i += 1
            continue
        if ch in (";", "\n", "|"):
            segments.append("".join(buf))
            buf = []
            if ch == "|" and i + 1 < n and cmd[i + 1] == "|":
                i += 2
            else:
                i += 1
            continue
        if ch == "&" and i + 1 < n and cmd[i + 1] == "&":
            segments.append("".join(buf))
            buf = []
            i += 2
            continue
        buf.append(ch)
        i += 1
    if buf:
        segments.append("".join(buf))
    return segments


def is_pr_create_command(cmd: str) -> bool:
    return any(
        SEGMENT_PR_RE.match(seg) or SEGMENT_SCRIPT_RE.match(seg)
        for seg in split_unquoted_segments(cmd)
    )


def decode_quoted(value: str) -> str:
    """Return value without the JSON quoting Antigravity may wrap it in."""
    if not value.startswith('"'):
        return value
    try:
        decoded = json.loads(value)
    except json.JSONDecodeError:
        return value
    return decoded if isinstance(decoded, str) else value


def is_pr_create_call(tool: str, args: dict, command_key: str) -> bool:
    """Return True if a tool call would open a pull request."""
    if tool.endswith("create_pull_request"):
        return True
    # Some agents route MCP calls through one generic tool that names the
    # real tool in its arguments, possibly JSON-quoted.
    if "mcp" in tool.lower() and any(
        str(value).strip('"').endswith("create_pull_request")
        for value in args.values()
    ):
        return True
    return is_pr_create_command(str(args.get(command_key, "")))


def marker_path(session_key: str, cwd: str) -> Path:
    digest = hashlib.sha256(f"{session_key}|{cwd}".encode()).hexdigest()[:20]
    marker_dir = Path(tempfile.gettempdir()) / "pre_pr_deslop_markers"
    marker_dir.mkdir(parents=True, exist_ok=True)
    return marker_dir / f"{digest}.seen"


def check_and_mark_first_attempt(session_key: str, cwd: str) -> bool:
    """Return True if this is the first PR-create attempt (and record it)."""
    mpath = marker_path(session_key, cwd)
    if mpath.exists():
        return False
    try:
        mpath.write_text("seen\n", encoding="utf-8")
    except OSError:
        pass
    return True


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

    cwd = str(payload.get("cwd") or "")

    # Antigravity format: {"toolCall": {"name": "run_command", "args":
    # {"CommandLine": "..."}}}
    if "toolCall" in payload:
        tool_call = payload.get("toolCall") or {}
        args = tool_call.get("args") or {}
        session_key = str(payload.get("conversationId") or "agy-default")
        tool = str(tool_call.get("name", ""))
        if "CommandLine" in args:
            command = decode_quoted(str(args["CommandLine"]))
            args = {**args, "CommandLine": command}
        if is_pr_create_call(tool, args, "CommandLine") and (
            check_and_mark_first_attempt(session_key, cwd)
        ):
            print(json.dumps({"decision": "deny", "reason": REASON}))
        # Other calls get no output: "allow" is documented as auto-approving,
        # while empty output keeps Antigravity's own permission check.
        return 0

    # Claude Code format: {"tool_name": "Bash", "tool_input": {"command":
    # "..."}}
    tool_input = payload.get("tool_input") or {}
    session_key = str(payload.get("session_id") or "claude-default")
    tool = str(payload.get("tool_name", ""))
    if is_pr_create_call(tool, tool_input, "command") and (
        check_and_mark_first_attempt(session_key, cwd)
    ):
        print(
            json.dumps(
                {
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": REASON,
                    }
                }
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
