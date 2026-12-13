#!/usr/bin/env python3
"""PreToolUse hook for Claude Code, Antigravity and Codex.

Denies two kinds of call:

- ``git commit --no-verify``, which would skip the repo's git hooks.
- A call that opens a pull request (``gh pr create``, ``gh_pr.py create``
  or a ``create_pull_request`` MCP tool), until the deslop skill has run.
  It has run when a receipt matches the current code and the transcript
  shows the skill. Codex needs only the receipt.

Codex is registered with ``--agent codex``.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deslop_receipt  # noqa: E402
import hook_io  # noqa: E402
from hook_io import decode_quoted  # noqa: E402

HOOKS_DIR = Path(__file__).resolve().parent
DESLOP_SKILL_PATH = str(HOOKS_DIR.parent / "skills" / "deslop" / "SKILL.md")
RECEIPT_SCRIPT = (HOOKS_DIR / "deslop_receipt.py").as_posix()
NO_VERIFY_REASON = (
    "git commit --no-verify skips the repo's git hooks. Commit without it "
    "and fix what the hooks report."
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


# A bash heredoc: keep the line that opens it, drop the body and terminator.
HEREDOC_RE = re.compile(
    r"(?<!<)(<<-?[ \t]*\\?(['\"]?)([A-Za-z_]\w*)\2[^\n]*\n)"
    r"(?:.*?\n)??[ \t]*\3[ \t]*(?=\r?\n|\)|$)",
    re.DOTALL,
)
HERE_STRING_RE = re.compile(r"@(['\"])[ \t]*\r?\n.*?\r?\n\1@", re.DOTALL)
WORD_RE = re.compile(r"""(?:"(?:\\.|[^"\\])*"|'[^']*'|[^\s"'])+""")
CD_COMMANDS = ("cd", "set-location", "pushd")
GIT_VALUE_OPTIONS = ("-C", "-c", "--git-dir", "--work-tree", "--namespace")
COMMIT_VALUE_OPTIONS = (
    "--message",
    "--file",
    "--author",
    "--date",
    "--reuse-message",
    "--reedit-message",
    "--fixup",
    "--squash",
    "--template",
    "--trailer",
)


def strip_data_blocks(cmd: str) -> str:
    """Remove heredoc bodies and PowerShell here-strings from cmd."""
    return HERE_STRING_RE.sub("''", HEREDOC_RE.sub(r"\1", cmd))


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


def split_commands(cmd: str) -> list[str]:
    """Return the separate commands in a shell line, without its data."""
    return split_unquoted_segments(strip_data_blocks(cmd))


def is_pr_create_segment(segment: str) -> bool:
    return bool(
        SEGMENT_PR_RE.match(segment) or SEGMENT_SCRIPT_RE.match(segment)
    )


def is_pr_create_command(cmd: str) -> bool:
    return any(is_pr_create_segment(seg) for seg in split_commands(cmd))


def skips_commit_hooks(segment: str) -> bool:
    """Return True if a command is ``git commit --no-verify`` (or -n)."""
    words = [w.strip("\"'") for w in WORD_RE.findall(segment)]
    while words and (words[0] == "&" or re.match(r"[A-Za-z_]\w*=", words[0])):
        words = words[1:]
    if not words or Path(words[0]).name.lower() not in ("git", "git.exe"):
        return False
    rest = iter(words[1:])
    for word in rest:
        if word in GIT_VALUE_OPTIONS:
            next(rest, None)
        elif not word.startswith("-"):
            if word != "commit":
                return False
            break
    for word in rest:
        if word == "--":
            return False
        if word == "--no-verify":
            return True
        if word in COMMIT_VALUE_OPTIONS:
            next(rest, None)
        elif re.match(r"-[^-]", word):
            for index, flag in enumerate(word[1:], start=1):
                if flag == "n":
                    return True
                if flag in "uS":  # The rest of the word is its value.
                    break
                if flag in "mFCct":
                    if index == len(word) - 1:
                        next(rest, None)
                    break
    return False


def is_pr_create_tool(tool: str, args: dict) -> bool:
    """Return True if an MCP tool call would open a pull request."""
    if tool.endswith("create_pull_request"):
        return True
    # Some agents route MCP calls through one generic tool that names the
    # real tool in its arguments, possibly JSON-quoted.
    return "mcp" in tool.lower() and any(
        str(value).strip('"').endswith("create_pull_request")
        for value in args.values()
    )


def find_command_dir(cmd: str, cwd: Path) -> Path:
    """Return the folder the PR command runs in, following any ``cd``."""
    for segment in split_commands(cmd):
        if is_pr_create_segment(segment):
            break
        words = [w.strip("\"'") for w in WORD_RE.findall(segment)]
        if len(words) > 1 and words[0].lower() in CD_COMMANDS:
            target = cwd / Path(words[-1]).expanduser()
            if target.is_dir():
                cwd = target
    return cwd


def read_entries(path: Path):
    """Yield the JSON objects of a transcript that mention deslop."""
    with path.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if "deslop" not in line:
                continue
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if isinstance(entry, dict):
                yield entry


def claude_entry_runs_deslop(entry: dict) -> bool:
    """Return True for a deslop skill call, or the user's typed /deslop."""
    content = (entry.get("message") or {}).get("content")
    if entry.get("type") == "assistant" and isinstance(content, list):
        return any(
            isinstance(item, dict)
            and item.get("type") == "tool_use"
            and item.get("name") == "Skill"
            and str((item.get("input") or {}).get("skill", "")).split(":")[-1]
            == "deslop"
            for item in content
        )
    return (
        entry.get("type") == "user"
        and (entry.get("origin") or {}).get("kind") == "human"
        and isinstance(content, str)
        and content.startswith("<command-")
        and "<command-name>/deslop</command-name>" in content
    )


def agy_entry_runs_deslop(entry: dict) -> bool:
    """Return True for a read of the skill file, or a typed /deslop."""
    if entry.get("type") == "PLANNER_RESPONSE":
        for call in entry.get("tool_calls") or []:
            if call.get("name") not in ("read_file", "view_file"):
                continue
            args = call.get("args") or {}
            raw = args.get("Path") or args.get("AbsolutePath") or ""
            path = decode_quoted(str(raw)).replace("\\", "/")
            if path.endswith("/deslop/SKILL.md"):
                return True
        return False
    if (
        entry.get("type") != "USER_INPUT"
        or entry.get("source") != "USER_EXPLICIT"
    ):
        return False
    # Only the metadata Antigravity adds, not what the user wrote or pasted.
    added = str(entry.get("content", "")).split("</USER_REQUEST>")[-1]
    return "/deslop is a [Slash Command]" in added and (
        "deslop/SKILL.md" in added.replace("\\", "/")
    )


def transcript_shows_deslop(agent: str, transcript: str) -> bool:
    """Return True if the transcript shows that the skill ran.

    A transcript that cannot be read also passes, which leaves the receipt
    as the only check instead of blocking every pull request.
    """
    path = Path(transcript).expanduser() if transcript else None
    if path is None or not path.is_file():
        return True
    if agent == "agy":
        matches = agy_entry_runs_deslop
        paths = [path, path.with_name("transcript_full.jsonl")]
    else:
        matches = claude_entry_runs_deslop
        paths = [path, *path.with_suffix("").glob("subagents/**/*.jsonl")]
    try:
        return any(
            matches(entry)
            for candidate in paths
            if candidate.is_file()
            for entry in read_entries(candidate)
        )
    except OSError:
        return True


def find_deslop_problem(
    agent: str, repo_dir: Path, transcript: str
) -> str | None:
    """Return why a pull request must wait, or None if it may open."""
    root = hook_io.find_repo_root(repo_dir)
    if root is None:
        missing = f"{repo_dir} is not in a git repository"
    elif not deslop_receipt.has_receipt(root):
        missing = "no deslop receipt matches the current code"
    elif agent != "codex" and not transcript_shows_deslop(agent, transcript):
        missing = "this session does not show the deslop skill running"
    else:
        return None
    how = (
        "invoke the deslop skill with the Skill tool"
        if agent == "claude"
        else f"read {DESLOP_SKILL_PATH} and follow it"
    )
    return (
        f"Pre-PR deslop gate: {missing}. From the repository, {how} on the "
        f"branch diff. Its last step runs `python {RECEIPT_SCRIPT}`. Then "
        "retry. Any later edit needs a new run."
    )


def deny(agent: str, reason: str) -> None:
    if agent == "agy":
        print(json.dumps({"decision": "deny", "reason": reason}))
        return
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": reason,
                }
            }
        )
    )


def main(argv: list[str]) -> int:
    payload = hook_io.read_payload()
    if not payload:
        return 0
    cwd = Path(str(payload.get("cwd") or Path.cwd()))

    if "toolCall" in payload:
        agent = "agy"
        tool_call = payload.get("toolCall") or {}
        args = tool_call.get("args") or {}
        tool = str(tool_call.get("name", ""))
        command = decode_quoted(str(args.get("CommandLine", "")))
        if args.get("Cwd"):
            cwd = Path(decode_quoted(str(args["Cwd"])))
        transcript = str(payload.get("transcriptPath") or "")
    else:
        agent = "codex" if "codex" in argv else "claude"
        args = payload.get("tool_input") or {}
        tool = str(payload.get("tool_name", ""))
        command = str(args.get("command", ""))
        transcript = str(payload.get("transcript_path") or "")

    reason = None
    if any(skips_commit_hooks(seg) for seg in split_commands(command)):
        reason = NO_VERIFY_REASON
    elif is_pr_create_tool(tool, args) or is_pr_create_command(command):
        reason = find_deslop_problem(
            agent, find_command_dir(command, cwd), transcript
        )
    # Other calls get no output. Antigravity documents "allow" as
    # auto-approving, while empty output keeps its own permission check.
    if reason:
        deny(agent, reason)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
