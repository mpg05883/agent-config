#!/usr/bin/env python3
"""Stop hook for Claude Code that keeps two claude.ai artifacts current.

A hook cannot publish an artifact itself. When a generated page differs
from the copy last published, this asks Claude to republish it, once per
session for each new version. After publishing, Claude records it with::

    python publish_check.py --mark NAME HASH

The record lives in this repo's git dir. A clone with no record has never
published, so it is never asked: it could overwrite the artifacts with
older pages. Run ``--mark`` there once to turn it on. Headless
``claude -p`` runs are skipped, because they have no publishing tool.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hook_io  # noqa: E402

AGENTS_DIR = Path(__file__).resolve().parents[1]
STATE_NAME = "agent-publish.json"
# How many [session, version] asks to remember for each page.
MAX_ASKED = 200
# name -> (generated page, artifact slug, artifact URL)
PAGES = {
    "skills": (
        "docs/skill-cheat-sheet-published.html",
        "7f9b780b-c578-4214-9d22-33fb346c159b",
        "https://claude.ai/artifact/GkwD5124iGMK5c6nbg2Pz2",
    ),
    "hooks": (
        "docs/hooks.html",
        "17377301-d946-4bfa-9e0d-657fba3ac5bd",
        "https://claude.ai/artifact/3sHCaq8WCP5tY3kPnNbu3z",
    ),
}


def hash_page(path: Path) -> str | None:
    """Return a short hash of the page's text, or None if it is missing."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, ValueError):
        return None
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def load_state(path: Path) -> dict:
    """Return the saved record, or an empty one."""
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        state = {}
    if not isinstance(state, dict):
        state = {}
    for key in ("published", "asked"):
        if not isinstance(state.get(key), dict):
            state[key] = {}
    return state


def list_asked(state: dict, name: str) -> list:
    """Return the [session, hash] pairs already asked about this page."""
    asked = state["asked"].get(name)
    if not isinstance(asked, list):
        return []
    return [pair for pair in asked if isinstance(pair, list)]


def find_stale(agents_dir: Path, state: dict, session: str) -> dict:
    """Return ``{name: hash}`` for the pages to ask about now."""
    stale = {}
    for name, (relative, _, _) in PAGES.items():
        digest = hash_page(agents_dir / relative)
        if (
            digest
            and state["published"].get(name) != digest
            and [session, digest] not in list_asked(state, name)
        ):
            stale[name] = digest
    return stale


def write_reason(agents_dir: Path, stale: dict) -> str:
    """Return the instruction that Claude gets."""
    script = (agents_dir / "hooks" / "publish_check.py").as_posix()
    # Ubuntu has no `python`. Matches register_hooks.build_command.
    python = "python" if os.name == "nt" else "python3"
    lines = [
        "Generated pages changed since they were last published. The user "
        "set up this hook so that you republish them without asking. Publish "
        "each file below as index.html of its existing private artifact, "
        "keeping the same slug, then run its command. If you have no "
        "artifact publishing tool, or publishing is refused, say so in one "
        "line and stop.",
    ]
    for name, digest in stale.items():
        relative, slug, url = PAGES[name]
        lines.append(
            f"- File: {(agents_dir / relative).as_posix()}\n"
            f"  Artifact: {url} (slug {slug})\n"
            f'  Then: {python} "{script}" --mark {name} {digest}'
        )
    return "\n".join(lines)


def is_headless() -> bool:
    """Return True if no person is attending this session.

    A nested ``claude -p`` keeps its parent's entrypoint, such as
    ``claude-desktop``, but reports itself as unattended. The entrypoint
    covers Claude Code versions that do not report attendance.
    """
    return (
        os.environ.get("CLAUDE_CODE_SESSION_ATTENDED") == "0"
        or os.environ.get("CLAUDE_CODE_ENTRYPOINT") == "sdk-cli"
    )


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--agents-dir", type=Path, default=AGENTS_DIR)
    parser.add_argument("--mark", nargs=2, metavar=("NAME", "HASH"))
    args = parser.parse_args(argv)
    state_path = hook_io.find_git_path(args.agents_dir, STATE_NAME)
    if state_path is None:
        return 0
    if args.mark:
        name, digest = args.mark
        if name not in PAGES:
            parser.error(f"unknown page {name}")
        state = load_state(state_path)
        state["published"][name] = digest
        state_path.write_text(json.dumps(state), encoding="utf-8")
        return 0

    payload = hook_io.read_payload()
    if not payload or payload.get("stop_hook_active") or is_headless():
        return 0
    session = str(payload.get("session_id", ""))
    state = load_state(state_path)
    if not state["published"]:
        return 0
    stale = find_stale(args.agents_dir, state, session)
    if not stale:
        return 0
    for name, digest in stale.items():
        asked = [*list_asked(state, name), [session, digest]]
        state["asked"][name] = asked[-MAX_ASKED:]
    state_path.write_text(json.dumps(state), encoding="utf-8")
    reason = write_reason(args.agents_dir, stale)
    print(json.dumps({"decision": "block", "reason": reason}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
