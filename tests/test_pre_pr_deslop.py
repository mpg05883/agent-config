"""Tests for the pre-PR deslop hook."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parents[1] / "hooks" / "pre_pr_deslop.py"

PR_COMMANDS = (
    "gh pr create --fill",
    "git push && gh pr create --draft",
    "python gh_pr.py create --title t",
    'python3 "C:\\Users\\a b\\gh-pr\\gh_pr.py" create --title t',
    "python ~/.gemini/config/skills/gh-pr/gh_pr.py --repo o/r create",
    "uv run python skills-extra/gemini/gh-pr/gh_pr.py create",
    "./gh_pr.py create",
)

OTHER_COMMANDS = (
    "gh pr list",
    "python gh_pr.py checks 3 --watch",
    "python gh_pr.py merge 3",
    'echo "python gh_pr.py create"',
    "cat gh_pr.py create.txt",
    "git commit -m 'create_pull_request'",
)


def run_hook(payload, tmp_path):
    """Run the hook with its markers kept under tmp_path."""
    temp_vars = dict.fromkeys(("TMPDIR", "TEMP", "TMP"), str(tmp_path))
    result = subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        check=True,
        env={**os.environ, **temp_vars},
    )
    return json.loads(result.stdout) if result.stdout.strip() else {}


def is_denied(output):
    nested = output.get("hookSpecificOutput", {})
    return "deny" in (output.get("decision"), nested.get("permissionDecision"))


def build_claude_payload(tool, tool_input):
    return {
        "session_id": "s",
        "cwd": "c",
        "tool_name": tool,
        "tool_input": tool_input,
    }


def build_agy_payload(name, args):
    return {
        "conversationId": "c",
        "cwd": "c",
        "toolCall": {"name": name, "args": args},
    }


@pytest.mark.parametrize("command", PR_COMMANDS)
def test_pr_command_is_denied_once(command, tmp_path):
    payload = build_claude_payload("Bash", {"command": command})
    assert is_denied(run_hook(payload, tmp_path))
    assert not is_denied(run_hook(payload, tmp_path))


@pytest.mark.parametrize("command", OTHER_COMMANDS)
def test_other_command_passes(command, tmp_path):
    payload = build_claude_payload("Bash", {"command": command})
    assert run_hook(payload, tmp_path) == {}


@pytest.mark.parametrize(
    "payload",
    (
        build_claude_payload(
            "mcp__github__create_pull_request", {"base": "m"}
        ),
        build_agy_payload(
            "run_command", {"CommandLine": "python gh_pr.py create"}
        ),
        build_agy_payload("mcp_github_create_pull_request", {}),
        build_agy_payload(
            "call_mcp_tool", {"ToolName": "create_pull_request"}
        ),
    ),
)
def test_each_route_is_denied(payload, tmp_path):
    assert is_denied(run_hook(payload, tmp_path))


def test_other_mcp_tool_passes(tmp_path):
    payload = build_claude_payload("mcp__github__list_pull_requests", {})
    assert run_hook(payload, tmp_path) == {}
