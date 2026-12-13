#!/usr/bin/env python3
"""PostToolUse hook for Claude Code, Antigravity and Codex.

Chains Python edit hygiene in order (no race conditions):
  1. ruff format <file>
  2. wrap_comments.wrap_file(<file>)  (79-char docstring/comment wrap)
  3. ruff check --select E501,W505 <file>
  4. report pathlib (PTH) errors, if the repo's config selects PTH

Skips non-.py files and anything under the top-level data/ folder. Passes
if ruff is unavailable.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hook_io  # noqa: E402
import wrap_comments  # noqa: E402

RULES = "E501,W505"
PATHLIB_RE = re.compile(r": PTH\d+ ")
PATCH_PREFIXES = ("*** Add File: ", "*** Update File: ", "*** Move to: ")


def read_edited_names(payload: dict) -> list[str]:
    """Return the paths that the tool call says it edited."""
    if "toolCall" in payload:
        args = (payload.get("toolCall") or {}).get("args") or {}
        raw = args.get("Path") or args.get("path") or args.get("file_path")
        return [hook_io.decode_quoted(str(raw))] if raw else []

    tool_input = payload.get("tool_input") or {}
    names = [tool_input.get("file_path") or tool_input.get("path")]
    # Codex's apply_patch carries the whole patch as its command.
    patch = tool_input.get("command") or tool_input.get("patch")
    if isinstance(patch, str):
        for line in patch.splitlines():
            for prefix in PATCH_PREFIXES:
                if line.startswith(prefix):
                    names.append(line[len(prefix) :])
    return [name for name in names if isinstance(name, str)]


def find_edited_files(payload: dict, cwd: Path) -> list[Path]:
    """Return the edited .py files that exist, outside data/ folders."""
    files = []
    for name in read_edited_names(payload):
        path = cwd / name
        inside = path.relative_to(cwd) if path.is_relative_to(cwd) else path
        if (
            path.suffix.lower() == ".py"
            and inside.parts[:1] != ("data",)
            and path.is_file()
            and path not in files
        ):
            files.append(path)
    return files


def tidy_file(path: Path, cwd: Path) -> str:
    """Format and rewrap one file. Return what ruff still reports."""
    ruff = hook_io.find_ruff(cwd)
    run_dir = str(cwd) if cwd.is_dir() else None

    def run(*args: str) -> subprocess.CompletedProcess[str] | None:
        try:
            return subprocess.run(
                [*ruff, *args, str(path)],
                cwd=run_dir,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
        except OSError:
            return None

    if ruff:
        run("format")
    try:
        wrap_comments.wrap_file(path)
    except (OSError, UnicodeDecodeError) as exc:
        print(
            f"post_edit: wrap_comments skipped {path}: {exc}", file=sys.stderr
        )
    if not ruff:
        return ""
    reports = []
    result = run("check", "--select", RULES)
    # 0 is clean, and 2 or more is a ruff setup error, which never blocks.
    if result is not None and result.returncode == 1:
        reports.append(
            f"Line-length violations in {path} (limit 79; rewrap, don't "
            f"shorten):\n{(result.stdout + result.stderr).strip()}"
        )
    # No --select, so only the rules this repo turned on are reported.
    result = run("check", "--force-exclude", "--output-format=concise")
    if result is not None and result.returncode == 1:
        found = [
            line
            for line in result.stdout.splitlines()
            if PATHLIB_RE.search(line)
        ]
        if found:
            reports.append("Use pathlib instead of os:\n" + "\n".join(found))
    return "\n\n".join(reports)


def main() -> int:
    payload = hook_io.read_payload()
    if not payload:
        return 0
    cwd = Path(str(payload.get("cwd") or Path.cwd()))
    reports = [
        tidy_file(path, cwd) for path in find_edited_files(payload, cwd)
    ]
    message = "\n\n".join(filter(None, reports))

    if "toolCall" in payload:
        result = f"Edit applied. {message}"
        print(json.dumps({"overwriteResult": result} if message else {}))
        return 0
    if not message:
        return 0
    print(message, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
