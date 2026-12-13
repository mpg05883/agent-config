"""Shared by the protect hooks: read a tool call, then deny or ask.

Claude Code and Antigravity can prompt the user from a hook. Codex cannot,
so there the call is denied until the user replies ``approve`` in chat.
``approve_prompt.py`` records that reply, which lets the same command through
once.
"""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hook_io  # noqa: E402

SHELL_TOOLS = ("Bash", "PowerShell", "run_command")
EDIT_TOOLS = ("Edit", "Write", "MultiEdit", "NotebookEdit")
AGY_EDIT_TOOLS = ("edit_file", "write_file")
# Each protect hook holds its own command, as both can ask at once.
KINDS = ("paths", "runs")
# Patch headers that change a file that is already there.
PATCH_PREFIXES = (
    "*** Add File: ",
    "*** Update File: ",
    "*** Delete File: ",
    "*** Move to: ",
)


@dataclass
class ToolCall:
    """One tool call, in the same shape for every agent."""

    agent: str
    cwd: Path
    session: str
    command: str = ""
    edited: list[str] = field(default_factory=list)
    dialect: str | None = None


def read_tool_call(payload: dict, argv: list[str]) -> ToolCall:
    """Parse a PreToolUse payload from Claude Code, Antigravity or Codex.

    Args:
        payload: The hook's stdin JSON.
        argv: The hook's arguments. ``--agent codex`` marks Codex.

    Returns:
        The call's shell command and edited paths, whichever it has.
    """
    cwd = Path(str(payload.get("cwd") or Path.cwd()))
    if "toolCall" in payload:
        tool_call = payload.get("toolCall") or {}
        args = tool_call.get("args") or {}
        tool = str(tool_call.get("name", ""))
        if args.get("Cwd"):
            cwd = Path(hook_io.decode_quoted(str(args["Cwd"])))
        call = ToolCall("agy", cwd, str(payload.get("conversationId", "")))
        if tool in SHELL_TOOLS:
            call.command = hook_io.decode_quoted(
                str(args.get("CommandLine", ""))
            )
        elif tool in AGY_EDIT_TOOLS and args.get("Path"):
            call.edited = [hook_io.decode_quoted(str(args["Path"]))]
        return call

    agent = "codex" if "codex" in argv else "claude"
    call = ToolCall(agent, cwd, str(payload.get("session_id", "")))
    tool = str(payload.get("tool_name", ""))
    tool_input = payload.get("tool_input") or {}
    if tool == "apply_patch":
        patch = str(tool_input.get("command") or tool_input.get("patch") or "")
        call.edited = [
            line[len(prefix) :].strip()
            for line in patch.splitlines()
            for prefix in PATCH_PREFIXES
            if line.startswith(prefix)
        ]
    elif tool in EDIT_TOOLS:
        name = tool_input.get("file_path") or tool_input.get("notebook_path")
        call.edited = [str(name)] if name else []
    else:
        call.command = str(tool_input.get("command", ""))
        if agent == "claude":
            call.dialect = "powershell" if tool == "PowerShell" else "posix"
    return call


def find_state_file(session: str, kind: str) -> Path:
    """Return the file that holds one session's pending approval."""
    folder = Path(tempfile.gettempdir()) / "agent_hook_approvals"
    digest = hashlib.sha256(session.encode("utf-8")).hexdigest()[:24]
    return folder / f"{digest}-{kind}.json"


def read_state(path: Path) -> dict:
    """Return the session's approval state, or an empty one."""
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        state = {}
    return state if isinstance(state, dict) else {}


def write_state(path: Path, state: dict) -> None:
    """Save the session's approval state."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state), encoding="utf-8")


def use_approval(session: str, command: str, kind: str) -> bool:
    """Spend the user's approval for command, or record that it waits.

    Args:
        session: The agent session the command belongs to.
        command: The exact command that needs approval.
        kind: The hook that asks, one of KINDS.

    Returns:
        True if the user had approved this command. The approval is spent.
    """
    path = find_state_file(session, kind)
    state = read_state(path)
    if state.get("approved") == command:
        write_state(path, {})
        return True
    write_state(path, {"pending": command})
    return False


def print_decision(agent: str, decision: str, reason: str) -> None:
    """Print a PreToolUse decision in the agent's format."""
    if agent == "agy":
        print(json.dumps({"decision": decision, "reason": reason}))
        return
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": decision,
                    "permissionDecisionReason": reason,
                }
            }
        )
    )


def deny(call: ToolCall, reason: str) -> None:
    """Block the call."""
    print_decision(call.agent, "deny", reason)


def ask(call: ToolCall, reason: str, kind: str) -> None:
    """Hold the call until the user approves it."""
    if call.agent == "claude":
        print_decision(call.agent, "ask", reason)
    elif call.agent == "agy":
        print_decision(call.agent, "force_ask", reason)
    elif not use_approval(call.session, call.command, kind):
        deny(
            call,
            f"{reason} Codex cannot prompt, so ask the user in chat. After "
            "they reply `approve`, run the same command again. Do not "
            "rephrase it.",
        )
