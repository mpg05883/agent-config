#!/usr/bin/env python3
"""UserPromptSubmit hook for Codex: record that the user replied approve.

Only the user's own message reaches this hook. It approves the one command
that a protect hook is holding for this session, and prints nothing.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import approval  # noqa: E402
import hook_io  # noqa: E402


def main() -> int:
    payload = hook_io.read_payload()
    session = str(payload.get("session_id", ""))
    reply = str(payload.get("prompt", "")).strip().strip("`.!").lower()
    for kind in approval.KINDS:
        path = approval.find_state_file(session, kind)
        state = approval.read_state(path)
        if not state:
            continue
        pending = state.get("pending")
        # Any other message withdraws an approval that was not used yet.
        if reply == "approve" and pending:
            approval.write_state(path, {"approved": pending})
        else:
            approval.write_state(path, {})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
