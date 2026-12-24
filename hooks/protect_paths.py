#!/usr/bin/env python3
"""PreToolUse hook: protect data, results, checkpoints and worktrees.

- Changing an existing file under the repo's ``data/`` folder is denied.
  Adding a new file there is allowed.
- Deleting or moving ``data/``, ``checkpoints/`` or
  ``experiments/*/results/``, and ``git clean -x``, ask the user first.
  ``git worktree remove`` asks if the worktree holds such files that git
  cannot restore. A linked worktree as a whole asks only if it links to
  other folders or holds changed, untracked or ignored files there; one
  with just tracked, unchanged files can be removed without a prompt.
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
COPY_COMMANDS = ("cp", "copy", "copy-item", "cpi")
# Commands that change the files they name.
WRITE_COMMANDS = (
    "ac",
    "add-content",
    "clc",
    "clear-content",
    "out-file",
    "sed",
    "set-content",
    "tee",
    "tee-object",
    "truncate",
)
# Commands whose arguments a later command in a pipe may act on.
LIST_COMMANDS = (
    "dir",
    "echo",
    "find",
    "gci",
    "get-childitem",
    "get-item",
    "gi",
    "ls",
    "printf",
)
SHELLS = ("bash", "sh", "zsh", "pwsh", "powershell")
# Options of sudo and xargs that take the next word as their value.
WRAPPERS = {"sudo": ("-u", "-g"), "xargs": ("-I", "-n", "-P", "-d", "-L")}
# Parameters that take a value. PowerShell accepts a prefix of each.
VALUE_PARAMS = (
    "destination",
    "encoding",
    "erroraction",
    "exclude",
    "filepath",
    "filter",
    "include",
    "literalpath",
    "newname",
    "path",
    "target-directory",
    "value",
)
PATH_PARAMS = ("path", "literalpath", "filepath")
PROTECTED_TOPS = ("data", "checkpoints")
REDIRECT_RE = re.compile(r"(<{1,3}|>{1,2})([&|]?)[ \t]*")
BRACE_RE = re.compile(r"(?<!\$)\{([^{}]*,[^{}]*)\}")
RECURSE_RE = re.compile(r"^(-[a-z]*r[a-z]*|--recursive|-recurse|/s)$", re.I)


def find_roots(path: Path) -> list[Path]:
    """Return every folder at or above path that holds ``.git``.

    The walk is over the written path, so a linked folder inside a worktree
    still counts as part of that worktree.
    """
    return [
        folder
        for folder in (path, *path.parents)
        if (folder / ".git").exists()
    ]


def split_parts(path: Path, cwd: Path) -> list[tuple[Path, tuple[str, ...]]]:
    """Return each repo root above path, or cwd, and path's parts below it.

    A dataset or model may be a git repo of its own, so every root counts.
    """
    path = Path(os.path.abspath(path))  # noqa: PTH100 (keep links unresolved)
    roots = find_roots(path) or [Path(os.path.abspath(cwd))]  # noqa: PTH100
    return [
        (root, path.relative_to(root).parts)
        for root in roots
        if path.is_relative_to(root)
    ]


def is_existing_data(path: Path, cwd: Path) -> bool:
    """Return True if path is a file already in the repo's data folder."""
    return path.is_file() and any(
        len(parts) > 1
        and parts[0].lower() == "data"
        and parts[-1] != ".gitkeep"
        for _, parts in split_parts(path, cwd)
    )


def is_protected(path: Path, cwd: Path) -> bool:
    """Return True if deleting path would lose data or results."""
    if not path.exists() and not path.is_symlink():
        return False
    if path.name == ".gitkeep":
        return False
    return any(
        is_protected_below(path, root, parts)
        for root, parts in split_parts(path, cwd)
    )


def is_protected_below(path: Path, root: Path, parts: tuple[str, ...]) -> bool:
    """Judge an existing path by its parts below one repo root."""
    lowered = [part.lower() for part in parts]
    if lowered and lowered[0] in PROTECTED_TOPS:
        return not is_restorable_worktree(root)
    if "checkpoints" in lowered:
        return True
    if lowered[:1] == ["experiments"] and lowered[2:3] == ["results"]:
        # Scratch files (``_preview.html``, ``*.tmp``) hold no results.
        scratch = path.is_file() and (
            lowered[-1].startswith("_") or lowered[-1].endswith(".tmp")
        )
        return not scratch
    if not path.is_dir():
        return False
    # A folder that holds one of these, such as the repo or an experiment.
    if Path(os.path.abspath(path)) == root:  # noqa: PTH100
        if (root / ".git").is_file():  # A linked worktree.
            return bool(find_links(root)) or holds_untracked_data(root)
        return any((root / top).exists() for top in PROTECTED_TOPS) or any(
            root.glob("experiments/*/results")
        )
    if lowered == ["experiments"]:
        return any(path.glob("*/results"))
    if len(lowered) == 2 and lowered[0] == "experiments":
        return (path / "results").exists()
    return False


def expand_braces(word: str) -> list[str]:
    """Return the words a shell makes from a ``{a,b}`` list."""
    match = BRACE_RE.search(word)
    if not match:
        return [word]
    head, tail = word[: match.start()], word[match.end() :]
    return [
        expanded
        for option in match[1].split(",")
        for expanded in expand_braces(head + option + tail)
    ]


def expand_word(word: str) -> list[str]:
    """Return the path texts one command word stands for."""
    items = []
    for braced in expand_braces(word):
        for item in braced.split(","):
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
            else:  # A PowerShell path is one part to POSIX Path.
                item = item.replace("\\", "/")
            if item.startswith("~"):
                item = str(Path(item).expanduser())
            items.append(item)
    return items


def resolve_words(word: str, cwd: Path) -> list[Path]:
    """Return the paths one command word names, cut at any wildcard."""
    paths = []
    for item in expand_word(word):
        kept = []
        for part in Path(item).parts:
            if any(char in part for char in "*?[") or re.search(
                r"(?<!\$)\{", part
            ):
                break
            kept.append(part)
        paths.append(cwd / Path(*kept) if kept else cwd)
    return paths


def find_sources(word: str, cwd: Path) -> list[tuple[Path, bool]]:
    """Return what one source word copies, with wildcards expanded.

    Returns:
        Each path, and True if its contents are copied instead of itself.
    """
    sources = []
    for item in expand_word(word):
        if any(char in item for char in "*?["):
            full = cwd / item
            anchor = Path(full.anchor)
            try:
                found = list(anchor.glob(str(full.relative_to(anchor))))
            except (OSError, ValueError):  # Not a pattern, such as sed's.
                found = []
            sources += [(path, False) for path in found]
        else:
            contents = item == "." or item.endswith(("/.", "\\."))
            sources.append((cwd / item, contents))
    return sources


def find_overwrite(
    dest: Path, sources: list[tuple[Path, bool]], cwd: Path
) -> Path | None:
    """Return an existing data file that writing to dest would replace."""
    if not dest.is_dir():
        return dest if is_existing_data(dest, cwd) else None
    # Only a folder that is in data, or holds it, is worth walking into.
    if not (dest / "data").exists() and not any(
        parts[:1] and parts[0].lower() == "data"
        for _, parts in split_parts(dest, cwd)
    ):
        return None
    for source, contents in sources:
        base = dest if contents else dest / source.name
        if source.is_dir():
            targets = (
                base / path.relative_to(source)
                for path in source.rglob("*")
                if path.is_file()
            )
        else:
            targets = [base]
        for target in targets:
            if is_existing_data(target, cwd):
                return target
    return None


def holds_untracked_data(folder: Path) -> bool:
    """Return True if a worktree has data that git cannot restore.

    That is a changed, untracked or ignored file under ``data/``,
    ``checkpoints/`` or ``experiments/*/results/``. Files git tracks and
    has not changed come back from the repo, so they do not count. If git
    fails, assume the worktree holds data.
    """
    # Without quotePath=false a non-ASCII name is printed as escapes.
    status = hook_io.run_git(
        folder,
        "-c",
        "core.quotePath=false",
        "status",
        "--porcelain",
        "--ignored",
        "-uall",
    )
    if status is None:
        return True
    for line in status.splitlines():
        # run_git strips the output, so the first status may lose a space.
        name = line.strip().split(None, 1)[-1].strip('"')
        parts = Path(name.split(" -> ")[-1]).parts
        lowered = [part.lower() for part in parts]
        if lowered[:1] and lowered[0] in PROTECTED_TOPS:
            return True
        if lowered[:1] == ["experiments"] and lowered[2:3] == ["results"]:
            return True
    return False


def find_links(folder: Path) -> list[str]:
    """Return the folder links inside a linked worktree."""
    if not (folder / ".git").is_file():  # Only a linked worktree has a file.
        return []
    result = worktree_links.scan_worktree(str(folder))
    return [link.path for link in result.links if Path(link.path).is_dir()]


def is_restorable_worktree(root: Path) -> bool:
    """Return True if every file under a worktree's ``data/`` is restorable.

    That holds for a linked worktree with no folder links and nothing
    changed, untracked or ignored under ``data/``, ``checkpoints/`` or
    ``experiments/*/results/``. Its ``data/`` is then only tracked files,
    such as ``.gitkeep``, which come back from the repo. A link or any
    other file could be real data, so those still ask.
    """
    if not (root / ".git").is_file():  # Only a linked worktree.
        return False
    return not find_links(root) and not holds_untracked_data(root)


def read_words(segment: str) -> list[str]:
    """Return a command's words, without what comes before the executable."""
    command = pre_shell.PREFIX_RE.sub("", segment, count=1)
    return [unquote(word) for word in pre_shell.WORD_RE.findall(command)]


def unquote(word: str) -> str:
    """Return word without one pair of quotes around it."""
    if len(word) > 1 and word[0] == word[-1] and word[0] in "\"'":
        return word[1:-1]
    return word


def split_redirects(segment: str, escape: str) -> tuple[str, list[str]]:
    """Take the redirections out of a command.

    Args:
        segment: One command.
        escape: The shell's escape character.

    Returns:
        The command without them, and the files its output is written to.
    """
    kept: list[str] = []
    targets = []
    quote = ""
    index = 0
    while index < len(segment):
        char = segment[index]
        if char == escape and quote != "'":
            kept.append(segment[index : index + 2])
            index += 2
            continue
        match = None if quote else REDIRECT_RE.match(segment, index)
        if not match:
            if char == quote:
                quote = ""
            elif not quote and char in "\"'":
                quote = char
            kept.append(char)
            index += 1
            continue
        # Drop a stream number before it, as in 2> or *>.
        before = "".join(kept)
        kept = [re.sub(r"(?<!\S)(?:\d+|[&*])$", "", before), " "]
        word = pre_shell.WORD_RE.match(segment, match.end())
        index = word.end() if word else match.end()
        is_copy = match[2] == "&" and word and re.fullmatch(r"\d+|-", word[0])
        if word and match[1].startswith(">") and not is_copy:
            targets.append(word[0])
    return "".join(kept), targets


def unwrap(words: list[str]) -> tuple[str, list[str], bool]:
    """Return the command that runs, past sudo and xargs.

    Returns:
        Its name, its arguments, and True if xargs feeds it more of them.
    """
    piped = False
    while words:
        verb = Path(words[0]).name.lower().removesuffix(".exe")
        words = words[1:]
        if verb not in WRAPPERS:
            return verb, words, piped
        piped = piped or verb == "xargs"
        while words and words[0].startswith("-"):
            option, words = words[0], words[1:]
            if option in WRAPPERS[verb]:
                words = words[1:]
    return "", [], piped


def read_args(verb: str, args: list[str]) -> tuple[dict[str, str], list[str]]:
    """Split arguments into named values and the other operands.

    Returns:
        The values of VALUE_PARAMS that were given, and the operands.
    """
    named: dict[str, str] = {}
    operands: list[str] = []
    rest = iter(args)
    for word in rest:
        if word == "--":
            operands += rest
        elif word.lower() in ("/s", "/q"):  # cmd switches, not paths.
            continue
        elif verb in ("cp", "mv") and re.fullmatch(r"-[a-zA-Z]*t", word):
            named["target-directory"] = next(rest, "")
        elif word.startswith("-"):
            name, _, value = word.lstrip("-").partition(":")
            if not value:
                name, _, value = name.partition("=")
            name = name.lower()
            full = next(
                (
                    param
                    for param in VALUE_PARAMS
                    if len(name) >= 3 and param.startswith(name)
                ),
                None,
            )
            if full:
                named[full] = unquote(value) if value else next(rest, "")
        else:
            operands.append(word)
    return named, operands


def find_roots_args(args: list[str]) -> list[str]:
    """Return the folders a ``find`` command searches."""
    roots = []
    for word in args:
        if word in ("-H", "-L", "-P"):
            continue
        if word.startswith(("-", "(", "!", "\\")):
            break
        roots.append(word)
    return roots or ["."]


def list_operands(segment: str) -> list[str] | None:
    """Return what a listing command names, or None if it is another."""
    verb, args, _ = unwrap(read_words(segment))
    if verb not in LIST_COMMANDS:
        return None
    if verb == "find":
        return find_roots_args(args)
    named, operands = read_args(verb, args)
    found = [named[name] for name in PATH_PARAMS if name in named] + operands
    return found or ([] if verb in ("echo", "printf") else ["."])


def match_worktrees(word: str, cwd: Path) -> list[Path]:
    """Return the worktree git finds by the last parts of its path."""
    listed = hook_io.run_git(cwd, "worktree", "list", "--porcelain") or ""
    found = []
    for item in expand_word(word):
        wanted = [os.path.normcase(part) for part in Path(item).parts]
        matches = [
            tree
            for tree in (
                Path(line.removeprefix("worktree "))
                for line in listed.splitlines()
                if line.startswith("worktree ")
            )
            if wanted
            and [os.path.normcase(p) for p in tree.parts][-len(wanted) :]
            == wanted
        ]
        if len(matches) == 1:  # git refuses a name that fits two.
            found += matches
    return found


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


def check_segment(
    segment: str,
    cwd: Path,
    dialect: str | None = None,
    listed: list[str] | None = None,
) -> tuple[str, str] | None:
    """Judge one command.

    Args:
        segment: The command.
        cwd: The folder it runs in.
        dialect: "posix", "powershell" or None if unknown.
        listed: What the last listing command named, which a pipe may feed
            to this one.

    Returns:
        ``("deny", reason)`` or ``("ask", reason)``, or None to let it run.
    """
    escapes = {"posix": "\\", "powershell": "`"}
    command = segment
    # An unknown shell is read both ways, so a redirection is not missed.
    for escape in [escapes[dialect]] if dialect else escapes.values():
        command, targets = split_redirects(segment, escape)
        for target in targets:
            for path in resolve_words(target, cwd):
                if is_existing_data(path, cwd):
                    return (
                        "deny",
                        f"Writing over {path} changes existing data.",
                    )

    verb, args, piped = unwrap(read_words(command))
    if verb == "git":
        return check_git(args, cwd)
    if verb in SHELLS:
        return check_shell_script(verb, args, cwd)
    if verb == "find":
        runs = [
            Path(word).name.lower()
            for flag, word in zip(args, args[1:], strict=False)
            if flag in ("-exec", "-execdir", "-ok")
        ]
        if "-delete" not in args and not set(runs) & set(DELETE_COMMANDS):
            return None
        verb, args = "rm", find_roots_args(args)

    named, operands = read_args(verb, args)
    paths = [named[name] for name in PATH_PARAMS if name in named]
    if verb in DELETE_COMMANDS or verb in MOVE_COMMANDS:
        fed = piped or not (paths or operands)
        operands = [word for word in operands if word != "{}"]
        if fed:
            paths += listed or []
    if verb in DELETE_COMMANDS:
        sources = [
            p for word in paths + operands for p in resolve_words(word, cwd)
        ]
        if any(map(RECURSE_RE.match, args)):
            for path in sources:
                reason = check_worktree_removal(path)
                if reason:
                    return "deny", reason
        return ask_if_protected(sources, cwd, "This deletes or moves")
    if verb in MOVE_COMMANDS or verb in COPY_COMMANDS:
        return check_transfer(verb, named, paths + operands, cwd)
    if verb in WRITE_COMMANDS:
        if verb == "sed" and not any(
            re.match(r"-[a-zA-Z]*i|--in-place", word) for word in args
        ):
            return None
        if not paths:
            every = verb in ("sed", "tee", "tee-object", "truncate")
            paths = operands if every else operands[:1]
        for word in paths:
            for path, _ in find_sources(word, cwd):
                if is_existing_data(path, cwd):
                    return (
                        "deny",
                        f"Writing over {path} changes existing data.",
                    )
    return None


def ask_if_protected(
    paths: list[Path], cwd: Path, doing: str
) -> tuple[str, str] | None:
    """Ask if any of the paths holds data or results."""
    for path in paths:
        if is_protected(path, cwd):
            return "ask", f"{doing} {path}."
    return None


def check_transfer(
    verb: str, named: dict[str, str], words: list[str], cwd: Path
) -> tuple[str, str] | None:
    """Judge a copy, move or rename."""
    moving = verb in MOVE_COMMANDS
    dest = named.get("destination") or named.get("target-directory")
    sources = words
    if not dest and "newname" in named and words:
        dest = str(Path(words[0]).parent / named["newname"])
    elif not dest and len(words) > 1:
        sources, dest = words[:-1], words[-1]
        if verb in ("ren", "rename-item"):
            dest = str(Path(sources[0]).parent / dest)
    if dest:
        copied = [s for word in sources for s in find_sources(word, cwd)]
        for path in resolve_words(dest, cwd):
            target = find_overwrite(path, copied, cwd)
            if target:
                doing = "Moving" if moving else "Writing"
                return "deny", f"{doing} over {target} changes existing data."
    if not moving:
        return None
    paths = [p for word in sources for p in resolve_words(word, cwd)]
    return ask_if_protected(paths, cwd, "This deletes or moves")


def check_shell_script(
    verb: str, args: list[str], cwd: Path
) -> tuple[str, str] | None:
    """Judge the script given to ``bash -c`` or ``pwsh -Command``."""
    posix = verb not in ("pwsh", "powershell")
    pattern = r"-[a-z]*c" if posix else r"-c(o(m(m(a(nd?)?)?)?)?)?"
    for flag, script in zip(args, args[1:], strict=False):
        if re.fullmatch(pattern, flag, re.I):
            dialect = "posix" if posix else "powershell"
            call = approval.ToolCall(
                "claude", cwd, "", script, dialect=dialect
            )
            return check_command(call)
    return None


def check_git(args: list[str], cwd: Path) -> tuple[str, str] | None:
    """Judge a git command that can delete files."""
    rest = list(args)
    while rest and rest[0].startswith("-"):
        option = rest.pop(0)
        if option == "-C" and rest:
            cwd = cwd / next(iter(expand_word(rest.pop(0))), ".")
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
        found = None
        for word in operands[1:]:
            # git also takes the last parts of a worktree's path.
            for path in resolve_words(word, cwd) + match_worktrees(word, cwd):
                reason = check_worktree_removal(path)
                if reason:
                    return "deny", reason
                # git deletes ignored files without asking.
                if (path / ".git").is_file() and holds_untracked_data(path):
                    found = "ask", f"This deletes data or results: {path}."
        return found
    elif command == "mv" and "-n" not in rest and "--dry-run" not in rest:
        return check_transfer("mv", {}, operands, cwd)
    elif command == "rm" and "--cached" not in rest:
        paths = [p for word in operands for p in resolve_words(word, cwd)]
        return ask_if_protected(paths, cwd, "This deletes")
    return None


def check_command(call: approval.ToolCall) -> tuple[str, str] | None:
    """Judge a shell command, following any ``cd`` in it."""
    found = None
    for segments in pre_shell.parse_commands(call.command, call.dialect):
        current = call.cwd
        outer: list[Path] = []
        listed: list[str] = []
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
            verdict = check_segment(segment, current, call.dialect, listed)
            names = list_operands(segment)
            listed = listed if names is None else names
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
