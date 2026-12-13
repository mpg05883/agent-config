"""Tests for the pre-PR deslop hook."""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "hooks" / "pre_pr_deslop.py"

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
        build_agy_payload(
            "call_mcp_tool", {"ToolName": '"create_pull_request"'}
        ),
    ),
)
def test_each_route_is_denied(payload, tmp_path):
    assert is_denied(run_hook(payload, tmp_path))


def test_other_mcp_tool_passes(tmp_path):
    payload = build_claude_payload("mcp__github__list_pull_requests", {})
    assert run_hook(payload, tmp_path) == {}


@pytest.mark.parametrize(
    "name, args",
    (
        ("call_mcp_tool", {"ToolName": "get_file_contents"}),
        ("call_mcp_tool", {"ToolName": "create_pull_request"}),
        ("mcp_github_create_pull_request", {}),
    ),
)
def test_agy_mcp_call_gets_no_permission_decision(name, args, tmp_path):
    payload = build_agy_payload(name, args)
    run_hook(payload, tmp_path)  # spends the one deny a PR call gets
    assert run_hook(payload, tmp_path) == {}


def test_agy_shell_command_gets_no_permission_decision(tmp_path):
    payload = build_agy_payload("run_command", {"CommandLine": "ls"})
    assert run_hook(payload, tmp_path) == {}


@pytest.mark.parametrize("command", PR_COMMANDS)
def test_agy_quoted_pr_command_is_denied(command, tmp_path):
    quoted = json.dumps(command)
    payload = build_agy_payload("run_command", {"CommandLine": quoted})
    assert is_denied(run_hook(payload, tmp_path))


@pytest.mark.parametrize(
    "tool",
    ("run_command", "call_mcp_tool", "mcp_github_create_pull_request"),
)
def test_agy_matcher_covers_each_route(tool):
    setup = (ROOT / "cli" / "setup.sh").read_text(encoding="utf-8")
    (matcher,) = re.findall(
        r'agy_data\["pre-pr-deslop"\].*?"matcher": "([^"]+)"', setup, re.DOTALL
    )
    assert re.fullmatch(matcher, tool)
