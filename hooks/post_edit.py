#!/usr/bin/env python3
"""PostToolUse hook for Antigravity and Claude Code.

Chains Python edit hygiene in order (no race conditions):
  1. ruff format <file>
  2. wrap_comments.wrap_file(<file>)  (79-char docstring/comment wrap)
  3. ruff check --select E501,W505 <file>

Skips non-.py files and gracefully warns/passes if ruff is unavailable.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wrap_comments  # noqa: E402

RULES = "E501,W505"


def ruff_prefix(cwd: Path) -> list[str] | None:
    if shutil.which("ruff"):
        return ["ruff"]
    if shutil.which("uv") and (cwd / "pyproject.toml").is_file():
        return ["uv", "run", "ruff"]
    return None


def extract_target(payload: dict) -> tuple[bool, Path | None, Path]:
    """Return (is_antigravity, target_file, cwd)."""
    cwd_raw = payload.get("cwd")
    cwd = Path(cwd_raw) if cwd_raw else Path.cwd()

    if "toolCall" in payload:
        args = (payload.get("toolCall") or {}).get("args") or {}
        raw_path = (
            args.get("Path") or args.get("path") or args.get("file_path")
        )
        return True, (Path(raw_path) if raw_path else None), cwd

    tool_input = payload.get("tool_input") or {}
    raw_path = tool_input.get("file_path") or tool_input.get("path")
    return False, (Path(raw_path) if raw_path else None), cwd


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

    is_agy, path, cwd = extract_target(payload)
    if path is None or path.suffix.lower() != ".py" or not path.is_file():
        if is_agy:
            print("{}")
        return 0

    ruff = ruff_prefix(cwd)

    # 1. Format with ruff
    if ruff:
        try:
            subprocess.run(
                [*ruff, "format", str(path)],
                cwd=str(cwd) if cwd.is_dir() else None,
                capture_output=True,
                text=True,
            )
        except OSError:
            pass

    # 2. Rewrap docstrings & standalone comments to 79 chars
    try:
        wrap_comments.wrap_file(path)
    except (OSError, UnicodeDecodeError) as exc:
        print(
            f"post_edit: wrap_comments skipped {path}: {exc}", file=sys.stderr
        )

    # 3. Check 79-char line-length rules
    if not ruff:
        if is_agy:
            print("{}")
        return 0

    try:
        res = subprocess.run(
            [*ruff, "check", "--select", RULES, str(path)],
            cwd=str(cwd) if cwd.is_dir() else None,
            capture_output=True,
            text=True,
        )
    except OSError:
        if is_agy:
            print("{}")
        return 0

    if res.returncode != 1:
        # 0 = clean; 2+ = ruff config/env error (never block edits)
        if is_agy:
            print("{}")
        return 0

    output = (res.stdout + res.stderr).strip()
    msg = (
        f"Line-length violations in {path} "
        f"(limit 79; rewrap, don't shorten):\n{output}"
    )
    if is_agy:
        print(json.dumps({"overwriteResult": f"Edit applied. {msg}"}))
        return 0

    print(msg, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
