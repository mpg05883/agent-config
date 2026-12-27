#!/usr/bin/env python3
"""PreToolUse hook for Claude Code, Antigravity and Codex.

Denies four kinds of call:

- ``git commit --no-verify``, which would skip the repo's git hooks.
- ``git clean -x`` or ``-X``, which deletes ignored files and can empty
  linked ``data/`` or ``results/`` folders in a worktree.
- A call that opens a pull request (``gh pr create``, ``gh_pr.py create``
  or a ``create_pull_request`` MCP tool), until the deslop skill has run.
  It has run when a receipt matches the current code and the transcript
  shows the skill. Codex needs only the receipt.
- A call that opens a pull request into ``main`` while the branch has a
  committed ``.md`` file with "handoff" in its name, in any capitalization.

Codex is registered with ``--agent codex``.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deslop_receipt  # noqa: E402
import experiment_gate  # noqa: E402
import hook_io  # noqa: E402
from hook_io import decode_quoted  # noqa: E402

HOOKS_DIR = Path(__file__).resolve().parent
DESLOP_SKILL_PATH = str(HOOKS_DIR.parent / "skills" / "deslop" / "SKILL.md")
RECEIPT_SCRIPT = (HOOKS_DIR / "deslop_receipt.py").as_posix()
NO_VERIFY_REASON = (
    "git commit --no-verify skips the repo's git hooks. Commit without it "
    "and fix what the hooks report."
)
CLEAN_IGNORED_REASON = (
    "git clean -x/-X removes ignored files and can empty linked data/ or "
    "results/ directories in a worktree. Remove specific untracked files "
    "instead."
)

# What may come before a command's executable: shell keywords, a PowerShell
# assignment and env assignments.
PREFIX = (
    r"^\s*(?:(?:if|then|elif|else|do|while|until|time|exec|command|nohup|env|!)"
    r"\s+|\$[\w:]+\s*=\s*"
    r"""|[A-Za-z_]\w*=(?:"(?:\\.|[^"\\])*"|'[^']*'|[^\s"'])*\s+)*"""
)
PREFIX_RE = re.compile(PREFIX)

# Matches a command segment whose executable is `gh pr create`.
SEGMENT_PR_RE = re.compile(
    PREFIX + r"(?:gh(?:\.exe)?)\s+pr\s+create(?:\s|$)",
    re.IGNORECASE,
)

# Matches Python running the gh-pr skill's `gh_pr.py create`.
SEGMENT_SCRIPT_RE = re.compile(
    PREFIX + r"(?:uv\s+run\s+(?:--\S+\s+)*)?"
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
DIALECTS = ("posix", "powershell")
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
PROTECTED_BASE = "main"
# gh pr create options whose value could look like a --base option.
TEXT_OPTIONS = ("-t", "--title", "-b", "--body", "-F", "--body-file")


def strip_data_blocks(cmd: str) -> str:
    """Remove heredoc bodies and PowerShell here-strings from cmd."""
    return HERE_STRING_RE.sub("''", HEREDOC_RE.sub(r"\1", cmd))


def split_shell(cmd: str, dialect: str) -> tuple[list[str], bool]:
    """Split a shell line into the commands it runs.

    Comments and line continuations are dropped. A command substitution or
    subshell becomes its own commands, between a "(" and a ")" entry.

    Args:
        cmd: The shell line, without heredoc bodies.
        dialect: "posix" or "powershell".

    Returns:
        The commands, and False if a quote or backtick was left open, which
        means the line is not valid in this dialect.
    """
    powershell = dialect == "powershell"
    escape = "`" if powershell else "\\"
    segments: list[str] = []
    buf: list[str] = []
    outer: list[tuple[list[str], str, str]] = []  # Around a nested command.
    quote = ""
    closer = ""
    i = 0

    def end_segment() -> None:
        segments.append("".join(buf))
        buf.clear()

    while i < len(cmd):
        ch = cmd[i]
        pair = cmd[i : i + 2]
        if quote == "'":
            buf.append(ch)
            if ch == "'":
                quote = ""
        elif ch == escape and i + 1 < len(cmd):
            if cmd[i + 1] in "\r\n":  # Line continuation.
                i += 3 if cmd[i + 1 : i + 3] == "\r\n" else 2
                if powershell:
                    buf.append(" ")
                continue
            buf.append(pair)
            i += 2
            continue
        elif not quote and ch == closer:
            end_segment()
            segments.append(")")
            buf, quote, closer = outer.pop()
            buf.append(ch)
        elif pair == "$(" or (ch == "(" and not quote):
            opened = "$(" if pair == "$(" else "("
            buf.append(opened)
            outer.append((buf, quote, closer))
            segments.append("(")
            buf, quote, closer = [], "", ")"
            i += len(opened)
            continue
        elif ch == "`" and not powershell:
            buf.append(ch)
            outer.append((buf, quote, closer))
            segments.append("(")
            buf, quote, closer = [], "", "`"
        elif quote:
            buf.append(ch)
            if ch == quote:
                quote = ""
        elif ch in "'\"":
            quote = ch
            buf.append(ch)
        elif pair == "${":
            end = cmd.find("}", i)
            end = len(cmd) - 1 if end < 0 else end
            buf.append(cmd[i : end + 1])
            i = end + 1
            continue
        elif powershell and pair == "<#":
            end = cmd.find("#>", i + 2)
            i = len(cmd) if end < 0 else end + 2
            continue
        elif ch == "#" and (not buf or buf[-1][-1] in " \t"):
            end = cmd.find("\n", i)
            i = len(cmd) if end < 0 else end
            continue
        elif ch in ";\n|)":
            end_segment()
        elif ch == "&":
            # Not the & of a redirection such as 2>&1.
            if cmd[i - 1 : i] in ("<", ">") or pair == "&>":
                buf.append(ch)
            else:
                end_segment()
        elif ch in "{}" and (
            powershell
            or (
                (not buf or buf[-1][-1] in " \t")
                and cmd[i + 1 : i + 2] in ("", " ", "\t", "\r", "\n", ";")
            )
        ):
            end_segment()
        else:
            buf.append(ch)
        i += 1

    closed = not quote and closer != "`"
    end_segment()
    while outer:
        buf, _, _ = outer.pop()
        end_segment()
    return segments, closed


def parse_commands(cmd: str, dialect: str | None = None) -> list[list[str]]:
    """Return the readings of a shell line, each a list of its commands.

    A known dialect gives one reading. An unknown one, or a line that is not
    valid in the known one, is read both ways so a gated command is not missed.
    """
    text = strip_data_blocks(cmd)
    if dialect:
        segments, closed = split_shell(text, dialect)
        if closed:
            return [segments]
    return [split_shell(text, each)[0] for each in DIALECTS]


def is_pr_create_segment(segment: str) -> bool:
    return bool(
        SEGMENT_PR_RE.match(segment) or SEGMENT_SCRIPT_RE.match(segment)
    )


def is_pr_create_command(cmd: str, dialect: str | None = None) -> bool:
    return any(
        is_pr_create_segment(segment)
        for segments in parse_commands(cmd, dialect)
        for segment in segments
    )


def skips_commit_hooks(segment: str) -> bool:
    """Return True if a command is ``git commit --no-verify`` (or -n)."""
    command = PREFIX_RE.sub("", segment, count=1)
    words = [w.strip("\"'") for w in WORD_RE.findall(command)]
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


def cleans_ignored_files(segment: str) -> bool:
    """Return True if a command is ``git clean`` with ``-x`` or ``-X``."""
    command = PREFIX_RE.sub("", segment, count=1)
    words = [w.strip("\"'") for w in WORD_RE.findall(command)]
    if not words or Path(words[0]).name.lower() not in ("git", "git.exe"):
        return False
    rest = iter(words[1:])
    for word in rest:
        if word in GIT_VALUE_OPTIONS:
            next(rest, None)
        elif not word.startswith("-"):
            if word != "clean":
                return False
            break
    else:
        return False
    for word in rest:
        if word == "--":
            return False
        if word in ("-e", "--exclude"):
            next(rest, None)
        elif re.match(r"-[^-]", word):
            for index, flag in enumerate(word[1:], start=1):
                if flag in ("x", "X"):
                    return True
                if flag == "e":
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


def resolve_cd_target(target: str, cwd: Path) -> Path | None:
    """Return the folder that ``cd target`` enters, or None if unknown."""
    if target == "-":
        return None
    known = {"HOME": str(Path.home()), **os.environ, "PWD": str(cwd)}
    expanded = re.sub(
        r"\$(?:env:)?(?:\{(\w+)\}|(\w+))",
        lambda match: known.get(match[1] or match[2], match[0]),
        target,
    )
    if os.name == "nt":  # Git Bash writes C:/x as /c/x.
        expanded = re.sub(r"^/([A-Za-z])(?=/|$)", r"\1:/", expanded)
    path = cwd / Path(expanded).expanduser()
    return path if path.is_dir() else None


def find_command_dir(
    cmd: str, cwd: Path, dialect: str | None = None
) -> tuple[Path, str | None]:
    """Find the folder the PR command runs in, following any ``cd``.

    Args:
        cmd: The shell line that holds the PR command.
        cwd: The folder the line starts in.
        dialect: "posix", "powershell" or None if unknown.

    Returns:
        The folder, and the first ``cd`` target that could not be followed,
        or None if all were.
    """
    for segments in parse_commands(cmd, dialect):
        current, unknown = cwd, None
        outer: list[tuple[Path, str | None]] = []
        for segment in segments:
            if is_pr_create_segment(segment) or (
                not is_pr_create_command(cmd, dialect)
                and ("--real" in segment or "sbatch" in segment.lower())
            ):
                return current, unknown
            if segment == "(":
                outer.append((current, unknown))
            elif segment == ")":
                current, unknown = outer.pop()
            command = PREFIX_RE.sub("", segment, count=1)
            words = [w.strip("\"'") for w in WORD_RE.findall(command)]
            if not words or words[0].lower() not in CD_COMMANDS:
                continue
            targets = [
                word
                for word in words[1:]
                if word == "-" or not (word.startswith("-") or word == "/d")
            ]
            target = targets[0] if targets else "~"
            entered = resolve_cd_target(target, current)
            if entered is None:
                unknown = unknown or target
            else:
                current = entered
    return cwd, None


def read_option(words: list[str], long: str, short: str) -> str | None:
    """Return the last value a command gives an option.

    Args:
        words: The command's words, quotes kept.
        long: The option's long name, such as "--base".
        short: The option's short name, such as "-B".

    Returns:
        The value without its quotes, or None if the option is not given.
    """
    value = None
    rest = iter(words)
    for word in rest:
        if word in (long, short):
            value = next(rest, "").strip("\"'")
        elif word.startswith(f"{long}="):
            value = word[len(long) + 1 :].strip("\"'")
        elif word.startswith(short) and not word.startswith("--"):
            value = word[len(short) :].lstrip("=").strip("\"'")
        elif word in TEXT_OPTIONS:
            next(rest, None)
    return value


def merge_readings(readings: list[list[tuple]]) -> list[tuple]:
    """Join the PR targets found by each reading of one shell line.

    The wrong dialect cuts a command at a line continuation and loses the
    options after it. So a target is dropped when the other reading of the
    same command has all it names and more. Readings that find different
    numbers of commands cannot be paired, so all their targets are kept.

    Args:
        readings: For each reading, one tuple per PR command, in order. A
            None in a tuple is a value the reading did not find.

    Returns:
        The tuples to check.
    """
    if len({len(found) for found in readings}) > 1:
        return [target for found in readings for target in found]

    def is_cut_short(target: tuple, other: tuple) -> bool:
        return target != other and all(
            a is None or a == b for a, b in zip(target, other, strict=True)
        )

    return [
        target
        for group in zip(*readings, strict=True)
        for target in group
        if not any(is_cut_short(target, other) for other in group)
    ]


def find_pr_targets(
    tool: str, args: dict, command: str, dialect: str | None
) -> list[tuple[str | None, str | None]]:
    """Return the (base, head) of each pull request a call would open.

    Args:
        tool: The tool's name.
        args: The tool's arguments.
        command: The shell line, or "" for a tool that runs none.
        dialect: "posix", "powershell" or None if unknown.

    Returns:
        One pair per pull request. None means the call does not name it.
    """
    if is_pr_create_tool(tool, args):
        # A generic MCP tool nests the real arguments, maybe as JSON text.
        nested = args.get("Arguments") or args.get("arguments") or args
        if isinstance(nested, str):
            try:
                nested = json.loads(nested)
            except ValueError:
                nested = {}
        if not isinstance(nested, dict):
            nested = {}
        # Antigravity passes string arguments JSON-quoted.
        base, head = (
            decode_quoted(value) if isinstance(value, str) else None
            for value in (nested.get("base"), nested.get("head"))
        )
        return [(base, head)]
    readings = []
    for segments in parse_commands(command, dialect):
        found = []
        for segment in filter(is_pr_create_segment, segments):
            words = WORD_RE.findall(PREFIX_RE.sub("", segment, count=1))
            found.append(
                (
                    read_option(words, "--base", "-B"),
                    read_option(words, "--head", "-H"),
                    # gh_pr.py has its own default base.
                    PROTECTED_BASE
                    if SEGMENT_SCRIPT_RE.match(segment)
                    else None,
                )
            )
        readings.append(found)
    return [
        (default if base is None else base, head)
        for base, head, default in merge_readings(readings)
    ]


def is_handoff_note(name: str) -> bool:
    """Check whether a committed file is a handoff note.

    Args:
        name: The file's path in the repository, with "/" separators.

    Returns:
        True for a ``.md`` file with "handoff" in its name, in any case.
    """
    lowered = name.rsplit("/", 1)[-1].lower()
    return lowered.endswith(".md") and "handoff" in lowered


def find_handoff_notes(root: Path, head: str | None) -> list[str]:
    """Return the handoff notes committed on a pull request's branch.

    Both the local branch and its pushed copy are read, so a removal counts
    only once it is committed and pushed.

    Args:
        root: The top folder of the repository.
        head: The branch the call names, or None for the current one.

    Returns:
        The paths of the notes, sorted.
    """
    branch = (head or "").split(":")[-1]
    if not branch or "$" in branch:
        branch = hook_io.run_git(root, "branch", "--show-current") or ""
    refs = [f"refs/heads/{branch}", f"refs/remotes/origin/{branch}"]
    if not head:
        refs.append("HEAD")
    notes = set()
    for ref in refs:
        listing = hook_io.run_git(
            root, "ls-tree", "-r", "-z", "--name-only", ref
        )
        notes.update(filter(is_handoff_note, (listing or "").split("\0")))
    return sorted(notes)


def find_handoff_problem(
    repo_dir: Path, targets: list[tuple[str | None, str | None]]
) -> str | None:
    """Check the branches of pull requests into main for handoff notes.

    Args:
        repo_dir: A folder in the repository the pull requests come from.
        targets: The (base, head) of each pull request, from
            ``find_pr_targets``.

    Returns:
        Why a pull request must wait, or None if all may open.
    """
    root = hook_io.find_repo_root(repo_dir)
    if root is None:
        return None
    for base, head in targets:
        if not base:
            ref = hook_io.run_git(
                root, "symbolic-ref", "refs/remotes/origin/HEAD"
            )
            base = (ref or "").removeprefix("refs/remotes/origin/")
        # An unknown or unexpanded base could be main.
        if base and "$" not in base and base != PROTECTED_BASE:
            continue
        notes = find_handoff_notes(root, head)
        if notes:
            return (
                f"Pre-PR handoff gate: this pull request targets "
                f"{PROTECTED_BASE} and the branch has {', '.join(notes)}. "
                "Remove them with `git rm`, commit, push and retry."
            )
    return None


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
        missing = f"no deslop receipt matches the current code in {repo_dir}"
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

    # Claude names its shell tool. The other agents can run either shell.
    dialect = None
    if agent == "claude":
        dialect = "powershell" if tool == "PowerShell" else "posix"

    reason = None
    if any(
        skips_commit_hooks(segment)
        for segments in parse_commands(command, dialect)
        for segment in segments
    ):
        reason = NO_VERIFY_REASON
    elif any(
        cleans_ignored_files(segment)
        for segments in parse_commands(command, dialect)
        for segment in segments
    ):
        reason = CLEAN_IGNORED_REASON
    elif is_pr_create_tool(tool, args) or is_pr_create_command(
        command, dialect
    ):
        repo_dir, unknown = find_command_dir(command, cwd, dialect)
        if unknown:
            reason = (
                f"Pre-PR deslop gate: cannot follow `cd {unknown}` from "
                f"{cwd}, so the repository to check is unknown. Use a literal "
                "path and retry."
            )
        else:
            # Before deslop, since removing a note outdates its receipt.
            targets = find_pr_targets(tool, args, command, dialect)
            reason = (
                find_handoff_problem(repo_dir, targets)
                or experiment_gate.pr_reason(repo_dir)
                or find_deslop_problem(agent, repo_dir, transcript)
            )
    elif "--real" in command or "sbatch" in command.lower():
        repo_dir, unknown = find_command_dir(command, cwd, dialect)
        root = hook_io.find_repo_root(cwd if unknown else repo_dir)
        if root:
            reason = experiment_gate.launch_reason(root, command)
    # Other calls get no output. Antigravity documents "allow" as
    # auto-approving, while empty output keeps its own permission check.
    if reason:
        deny(agent, reason)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
