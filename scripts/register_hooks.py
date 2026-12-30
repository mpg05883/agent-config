#!/usr/bin/env python3
"""Register the shared hooks for Claude Code, Antigravity and Codex.

``cli/setup.sh`` runs this. It edits only these three user files, and keeps
any hooks in them that are not from this repo:

- ``~/.claude/settings.json``
- ``~/.gemini/config/hooks.json``
- ``~/.codex/hooks.json``

Safe to run again: it replaces its own entries.
"""

from __future__ import annotations

import argparse
import json
import os
import shlex
import sys
from pathlib import Path

# Every script this repo has registered, so old entries are replaced too.
OUR_SCRIPTS = (
    "link_skills.py",
    "build_cheatsheet.py",
    "pre_pr_deslop.py",
    "pre_commit_check.py",
    "pre_shell.py",
    "post_edit.py",
    "done_check.py",
    "task_check.py",
    "protect_paths.py",
    "protect_runs.py",
    "approve_prompt.py",
    "cleanup_merged.py",
    "build_hooks_page.py",
    "publish_check.py",
)
OLD_AGY_NAMES = ("pre-pr-deslop", "python-quality", "agent-hooks")
# The Stop prompt that done_check.py replaces.
OLD_STOP_PROMPT = "check that a verification command ran this turn"
EDIT_TIMEOUT = 30
SHELL_TIMEOUT = 30
# Above done_check.TEST_TIMEOUT, so a full test run is not cut off early.
STOP_TIMEOUT = 1900
CLEANUP_TIMEOUT = 60


def build_command(agents_dir: Path, script: str, *args: str) -> str:
    """Return the shell command that runs one hook on this machine."""
    folder = "scripts" if script.startswith(("link_", "build_")) else "hooks"
    path = str(agents_dir / folder / script)
    if os.name == "nt":
        path = path.replace("\\", "/")
        quoted = f'"{path}"' if " " in path else path
        return " ".join(("python", quoted, *args))
    return " ".join(("python3", shlex.quote(path), *args))


def build_hook(command: str, timeout: int, **extra: str) -> dict:
    return {
        "type": "command",
        "command": command,
        "timeout": timeout,
        **extra,
    }


def is_ours(hook: object, agents_dir: Path) -> bool:
    """Return True for a hook that an earlier run of this script added."""
    if not isinstance(hook, dict):
        return False
    if hook.get("type") == "prompt":
        return OLD_STOP_PROMPT in str(hook.get("prompt", ""))
    command = str(hook.get("command", "")).replace("\\", "/")
    # Only this repo's own folders, so a user's post_edit.py elsewhere stays.
    roots = ("/.agents", agents_dir.as_posix())
    return any(
        f"{root}/{folder}/{script}" in command
        for root in roots
        for folder in ("hooks", "scripts")
        for script in OUR_SCRIPTS
    )


def replace_entries(
    hooks: dict, wanted: dict[str, list[dict]], agents_dir: Path
) -> None:
    """Drop this repo's old hooks from every event, then add wanted."""
    for event, entries in list(hooks.items()):
        if not isinstance(entries, list):
            continue
        kept = []
        for entry in entries:
            if not isinstance(entry, dict) or not isinstance(
                entry.get("hooks"), list
            ):
                kept.append(entry)
                continue
            others = [h for h in entry["hooks"] if not is_ours(h, agents_dir)]
            if others:
                kept.append({**entry, "hooks": others})
        hooks[event] = kept
    for event, entries in wanted.items():
        current = hooks.setdefault(event, [])
        if isinstance(current, list):
            current.extend(entries)
        else:
            print(f"  [warn] hooks.{event} is not a list", file=sys.stderr)
    for event in [e for e, entries in hooks.items() if entries == []]:
        del hooks[event]


def build_claude_hooks(agents_dir: Path) -> dict[str, list[dict]]:
    def entry(script: str, timeout: int, matcher: str | None = None) -> dict:
        hooks = [build_hook(build_command(agents_dir, script), timeout)]
        return (
            {"matcher": matcher, "hooks": hooks}
            if matcher
            else {"hooks": hooks}
        )

    return {
        "SessionStart": [
            entry("link_skills.py", 10),
            entry("build_cheatsheet.py", 10),
            entry("build_hooks_page.py", 10),
            entry("cleanup_merged.py", CLEANUP_TIMEOUT),
        ],
        "PreToolUse": [
            entry("pre_shell.py", SHELL_TIMEOUT, "Bash|PowerShell"),
            entry("pre_shell.py", SHELL_TIMEOUT, "mcp__.*create_pull_request"),
            entry(
                "protect_paths.py",
                SHELL_TIMEOUT,
                "Bash|PowerShell|Edit|Write|MultiEdit|NotebookEdit",
            ),
            entry("protect_runs.py", SHELL_TIMEOUT, "Bash|PowerShell"),
        ],
        "PostToolUse": [
            entry("post_edit.py", EDIT_TIMEOUT, "Edit|Write|MultiEdit")
        ],
        "Stop": [
            entry("done_check.py", STOP_TIMEOUT),
            entry("publish_check.py", SHELL_TIMEOUT),
        ],
        "TaskCompleted": [entry("task_check.py", STOP_TIMEOUT)],
    }


def build_codex_hooks(agents_dir: Path) -> dict[str, list[dict]]:
    def entry(script: str, timeout: int, matcher: str | None = None) -> dict:
        command = build_command(agents_dir, script, "--agent", "codex")
        extra = {"commandWindows": command} if os.name == "nt" else {}
        hooks = [build_hook(command, timeout, **extra)]
        return (
            {"matcher": matcher, "hooks": hooks}
            if matcher
            else {"hooks": hooks}
        )

    return {
        "SessionStart": [entry("cleanup_merged.py", CLEANUP_TIMEOUT)],
        "UserPromptSubmit": [entry("approve_prompt.py", SHELL_TIMEOUT)],
        "PreToolUse": [
            entry(
                "pre_shell.py",
                SHELL_TIMEOUT,
                "Bash|mcp__.*create_pull_request",
            ),
            entry(
                "protect_paths.py",
                SHELL_TIMEOUT,
                "Bash|apply_patch|Edit|Write",
            ),
            entry("protect_runs.py", SHELL_TIMEOUT, "Bash"),
        ],
        "PostToolUse": [
            entry("post_edit.py", EDIT_TIMEOUT, "apply_patch|Edit|Write")
        ],
        "Stop": [entry("done_check.py", STOP_TIMEOUT)],
    }


def build_agy_hooks(agents_dir: Path) -> dict:
    def handler(script: str, timeout: int, *args: str) -> dict:
        command = build_command(agents_dir, script, *args)
        return build_hook(command, timeout)

    return {
        "SessionStart": [
            handler("cleanup_merged.py", CLEANUP_TIMEOUT, "--agent", "agy")
        ],
        "PreToolUse": [
            {
                "matcher": "run_command|call_mcp_tool|.*create_pull_request",
                "hooks": [handler("pre_shell.py", SHELL_TIMEOUT)],
            },
            {
                "matcher": "run_command|edit_file|write_file",
                "hooks": [handler("protect_paths.py", SHELL_TIMEOUT)],
            },
            {
                "matcher": "run_command",
                "hooks": [handler("protect_runs.py", SHELL_TIMEOUT)],
            },
        ],
        "PostToolUse": [
            {
                "matcher": "edit_file|write_file",
                "hooks": [handler("post_edit.py", EDIT_TIMEOUT)],
            }
        ],
        # Antigravity lists Stop handlers directly, with no matcher.
        "Stop": [handler("done_check.py", STOP_TIMEOUT)],
    }


def load_config(path: Path) -> dict | None:
    """Return the file's JSON object, or None if it must not be changed."""
    if not path.is_file() or not path.stat().st_size:
        return {}
    try:
        loaded = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        print(f"  [warn] {path} has invalid JSON ({exc})", file=sys.stderr)
        return None
    if not isinstance(loaded, dict):
        print(f"  [warn] {path} is not a JSON object", file=sys.stderr)
        return None
    return loaded


def write_config(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    scratch = path.with_name(path.name + ".tmp")
    scratch.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    scratch.replace(path)


def register_hooks_table(
    path: Path, wanted: dict[str, list[dict]], agents_dir: Path
) -> None:
    """Register into a file that keeps its events under a "hooks" key."""
    data = load_config(path)
    if data is None:
        return
    hooks = data.setdefault("hooks", {})
    if not isinstance(hooks, dict):
        print(f"  [warn] hooks in {path} is not an object", file=sys.stderr)
        return
    replace_entries(hooks, wanted, agents_dir)
    write_config(path, data)
    print(f"  [ok] {path}")


def register_agy(path: Path, agents_dir: Path) -> None:
    data = load_config(path)
    if data is None:
        return
    for name in OLD_AGY_NAMES:
        data.pop(name, None)
    data["agent-hooks"] = build_agy_hooks(agents_dir)
    write_config(path, data)
    print(f"  [ok] {path}")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--home", type=Path, default=Path.home())
    parser.add_argument(
        "--agents-dir",
        type=Path,
        default=Path(__file__).resolve().parents[1],
    )
    args = parser.parse_args(argv)
    register_hooks_table(
        args.home / ".claude" / "settings.json",
        build_claude_hooks(args.agents_dir),
        args.agents_dir,
    )
    register_agy(
        args.home / ".gemini" / "config" / "hooks.json", args.agents_dir
    )
    register_hooks_table(
        args.home / ".codex" / "hooks.json",
        build_codex_hooks(args.agents_dir),
        args.agents_dir,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
