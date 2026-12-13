#!/usr/bin/env python3
"""PreToolUse hook: protect data, results, checkpoints and worktrees.

- Changing an existing file under the repo's ``data/`` folder is denied.
  Adding a new file there is allowed.
- Deleting or moving ``data/``, ``checkpoints/`` or
  ``experiments/*/results/``, and ``git clean -x``, ask the user first.
- Removing a worktree that still links to another folder is denied, because
  the removal can follow the link and delete the real files.

It reads the command text, so a script that writes into ``data/`` is not
caught.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

HOOKS_DIR = Path(__file__).resolve().parent
LINKS_DIR = (
    HOOKS_DIR.parent / "skills" / "finishing-a-development-branch" / "scripts"
)
sys.path.insert(0, str(HOOKS_DIR))
sys.path.insert(0, str(LINKS_DIR))
import approval  # noqa: E402
import hook_io  # noqa: E402
import pre_shell  # noqa: E402
import worktree_links  # noqa: E402

DELETE_COMMANDS = ("rm", "rmdir", "rd", "del", "erase", "remove-item", "ri")
MOVE_COMMANDS = ("mv", "move", "move-item", "mi", "ren", "rename-item")
COPY_COMMANDS = ("cp", "copy", "copy-item", "cpi", "tee", "set-content")
PROTECTED_TOPS = ("data", "checkpoints")
REDIRECT_RE = re.compile(r"(?<![<>=-])(?:\d|&)?>{1,2}(?!&)\s*")
RECURSE_RE = re.compile(r"^(-[a-z]*r[a-z]*|--recursive|-recurse|/s)$", re.I)


def find_root(path: Path) -> Path | None:
    """Return the closest folder above path that holds ``.git``.

    The walk is over the written path, so a linked folder inside a worktree
    still counts as part of that worktree.
    """
    for folder in (path, *path.parents):
        if (folder / ".git").exists():
            return folder
    return None


def split_parts(path: Path, cwd: Path) -> tuple[Path, tuple[str, ...]]:
    """Return path's repo root, or cwd, and path's parts below it."""
    path = Path(os.path.abspath(path))  # noqa: PTH100 (keep links unresolved)
    root = find_root(path) or Path(os.path.abspath(cwd))  # noqa: PTH100
    if not path.is_relative_to(root):
        return root, ()
    return root, path.relative_to(root).parts


def is_existing_data(path: Path, cwd: Path) -> bool:
    """Return True if path is a file already in the repo's data folder."""
    _, parts = split_parts(path, cwd)
    return (
        len(parts) > 1
        and parts[0].lower() == "data"
        and parts[-1] != ".gitkeep"
        and path.is_file()
    )


def is_protected(path: Path, cwd: Path) -> bool:
    """Return True if deleting path would lose data or results."""
    if not path.exists() and not path.is_symlink():
        return False
    root, parts = split_parts(path, cwd)
    lowered = [part.lower() for part in parts]
    if path.name == ".gitkeep":
        return False
    if lowered and lowered[0] in PROTECTED_TOPS:
        return True
    if "checkpoints" in lowered:
        return True
    if lowered[:1] == ["experiments"] and lowered[2:3] == ["results"]:
        return True
    if not path.is_dir():
        return False
    # A folder that holds one of these, such as the repo or an experiment.
    if Path(os.path.abspath(path)) == root:  # noqa: PTH100
        return any((root / top).exists() for top in PROTECTED_TOPS) or any(
            root.glob("experiments/*/results")
        )
    if lowered == ["experiments"]:
        return any(path.glob("*/results"))
    if len(lowered) == 2 and lowered[0] == "experiments":
        return (path / "results").exists()
    return False


def resolve_words(word: str, cwd: Path) -> list[Path]:
    """Return the paths one command word names, cut at any wildcard."""
    paths = []
    for item in word.split(","):
        item = item.strip("\"'")
        if not item:
            continue
        item = re.sub(
            r"\$(?:env:)?(?:\{(\w+)\}|(\w+))",
            lambda match: os.environ.get(match[1] or match[2], match[0]),
            item,
        )
        if os.name == "nt":  # Git Bash writes C:/x as /c/x.
            item = re.sub(r"^/([A-Za-z])(?=/|$)", r"\1:/", item)
        parts = Path(item).expanduser().parts
        kept = []
        for part in parts:
            if any(char in part for char in "*?["):
                break
            kept.append(part)
        paths.append(cwd / Path(*kept) if kept else cwd)
    return paths


def find_links(folder: Path) -> list[str]:
    """Return the folder links inside a linked worktree."""
    if not (folder / ".git").is_file():  # Only a linked worktree has a file.
        return []
    result = worktree_links.scan_worktree(str(folder))
    return [link.path for link in result.links if Path(link.path).is_dir()]


def read_words(segment: str) -> list[str]:
    """Return a command's words, without what comes before the executable."""
    command = pre_shell.PREFIX_RE.sub("", segment, count=1)
    return [word.strip("\"'") for word in pre_shell.WORD_RE.findall(command)]


def find_redirect_targets(segment: str) -> list[str]:
    """Return the files a command's output redirections write to."""
    targets = []
    for match in REDIRECT_RE.finditer(segment):
        # Skip a ">" that sits inside quotes.
        before = segment[: match.start()]
        if before.count('"') % 2 or before.count("'") % 2:
            continue
        word = pre_shell.WORD_RE.match(segment, match.end())
        if word:
            targets.append(word[0])
    return targets


def check_worktree_removal(folder: Path) -> str | None:
    """Return why this worktree must not be removed yet, or None."""
    links = find_links(folder)
    if not links:
        return None
    script = (LINKS_DIR / "worktree_links.py").as_posix()
    return (
        f"{folder} still links to other folders ({', '.join(links[:3])}). "
        "Removing it can delete the real files behind them. First run "
        f'`python "{script}" unlink "{folder}"`, then remove the worktree.'
    )


def check_segment(segment: str, cwd: Path) -> tuple[str, str] | None:
    """Judge one command.

    Returns:
        ``("deny", reason)`` or ``("ask", reason)``, or None to let it run.
    """
    for target in find_redirect_targets(segment):
        for path in resolve_words(target, cwd):
            if is_existing_data(path, cwd):
                return "deny", f"Writing over {path} changes existing data."

    words = read_words(segment)
    if not words:
        return None
    verb = Path(words[0]).name.lower().removesuffix(".exe")
    args = words[1:]
    flags = [word for word in args if word.startswith("-")]
    operands = [word for word in args if not word.startswith(("-", "/s"))]

    if verb == "git":
        return check_git(args, cwd)
    if verb == "find" and "-delete" in args:
        verb, operands = "rm", operands[:1] or ["."]
    if verb in DELETE_COMMANDS or verb in MOVE_COMMANDS:
        paths = [p for word in operands for p in resolve_words(word, cwd)]
        sources = paths
        if verb in MOVE_COMMANDS and len(paths) > 1:
            sources = paths[:-1]
            if is_existing_data(paths[-1], cwd):
                return (
                    "deny",
                    f"Moving over {paths[-1]} changes existing data.",
                )
        if verb in DELETE_COMMANDS and any(map(RECURSE_RE.match, args)):
            for path in sources:
                reason = check_worktree_removal(path)
                if reason:
                    return "deny", reason
        for path in sources:
            if is_protected(path, cwd):
                return "ask", f"This deletes or moves {path}."
    elif verb in COPY_COMMANDS and operands:
        # The destination is last, or the first word for Set-Content and tee.
        chosen = operands if verb in ("tee", "set-content") else operands[-1:]
        if flags and verb == "set-content":
            chosen = operands[:1]
        for word in chosen:
            for path in resolve_words(word, cwd):
                if is_existing_data(path, cwd):
                    return (
                        "deny",
                        f"Writing over {path} changes existing data.",
                    )
    return None


def check_git(args: list[str], cwd: Path) -> tuple[str, str] | None:
    """Judge a git command that can delete files."""
    rest = list(args)
    while rest and rest[0].startswith("-"):
        option = rest.pop(0)
        if option == "-C" and rest:
            cwd = cwd / rest.pop(0)
        elif option in pre_shell.GIT_VALUE_OPTIONS and rest:
            rest.pop(0)
    if not rest:
        return None
    command, rest = rest[0], rest[1:]
    operands = [word for word in rest if not word.startswith("-")]
    if command == "clean":
        short = "".join(w[1:] for w in rest if re.match(r"-[^-]", w))
        dry = "n" in short or "--dry-run" in rest
        if "x" in short.lower() and not dry:
            return "ask", "git clean -x deletes ignored files, such as data."
    elif command == "worktree" and operands[:1] == ["remove"]:
        for word in operands[1:]:
            for path in resolve_words(word, cwd):
                reason = check_worktree_removal(path)
                if reason:
                    return "deny", reason
    elif command == "rm" and "--cached" not in rest:
        for word in operands:
            for path in resolve_words(word, cwd):
                if is_protected(path, cwd):
                    return "ask", f"This deletes {path}."
    return None


def check_command(call: approval.ToolCall) -> tuple[str, str] | None:
    """Judge a shell command, following any ``cd`` in it."""
    found = None
    for segments in pre_shell.parse_commands(call.command, call.dialect):
        current = call.cwd
        outer: list[Path] = []
        for segment in segments:
            if segment == "(":
                outer.append(current)
                continue
            if segment == ")":
                current = outer.pop() if outer else current
                continue
            words = read_words(segment)
            if words and words[0].lower() in pre_shell.CD_COMMANDS:
                targets = [w for w in words[1:] if not w.startswith("-")]
                entered = pre_shell.resolve_cd_target(
                    targets[0] if targets else "~", current
                )
                current = entered or current
                continue
            verdict = check_segment(segment, current)
            if verdict and verdict[0] == "deny":
                return verdict
            found = found or verdict
    return found


def main(argv: list[str]) -> int:
    payload = hook_io.read_payload()
    if not payload:
        return 0
    call = approval.read_tool_call(payload, argv)
    for name in call.edited:
        path = call.cwd / name
        if is_existing_data(path, call.cwd):
            approval.deny(
                call,
                f"{path} is existing data, which must not be changed. Write "
                "a new file instead.",
            )
            return 0
    if not call.command:
        return 0
    verdict = check_command(call)
    if verdict:
        if verdict[0] == "deny":
            approval.deny(call, verdict[1])
        else:
            approval.ask(call, verdict[1], "paths")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
