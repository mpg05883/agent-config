"""Tests for the pre-shell hook: the deslop gate and --no-verify."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "hooks" / "pre_shell.py"
RECEIPT = ROOT / "hooks" / "deslop_receipt.py"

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


def run_hook(payload, repo, *args):
    """Run the hook with the payload's cwd set to repo."""
    result = subprocess.run(
        [sys.executable, str(HOOK), *args],
        input=json.dumps({**payload, "cwd": str(repo)}),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return json.loads(result.stdout) if result.stdout.strip() else {}


def git(repo, *args):
    subprocess.run(
        ["git", "-C", str(repo), *args], check=True, capture_output=True
    )


@pytest.fixture
def repo(tmp_path):
    path = tmp_path / "repo"
    path.mkdir()
    git(path, "init", "-q")
    git(path, "config", "user.name", "Test")
    git(path, "config", "user.email", "test@example.com")
    (path / "a.py").write_text("A = 1\n", encoding="utf-8")
    git(path, "add", "a.py")
    git(path, "commit", "-qm", "first")
    return path


def write_receipt(repo):
    subprocess.run(
        [sys.executable, str(RECEIPT), str(repo)],
        check=True,
        capture_output=True,
    )


def write_transcript(tmp_path, *entries):
    path = tmp_path / "transcript.jsonl"
    lines = [json.dumps(entry) for entry in entries]
    path.write_text("\n".join(lines), encoding="utf-8")
    return str(path)


SKILL_CALL = {
    "type": "assistant",
    "message": {
        "content": [
            {
                "type": "tool_use",
                "name": "Skill",
                "input": {"skill": "deslop"},
            }
        ]
    },
}
TYPED = {
    "type": "user",
    "origin": {"kind": "human"},
    "message": {
        "content": (
            "<command-message>deslop</command-message>\n"
            "<command-name>/deslop</command-name>"
        )
    },
}
# A mention of the command in a tool result or a pasted log is not a run.
QUOTED = {
    "type": "user",
    "message": {
        "content": [{"type": "tool_result", "content": "/deslop Skill"}]
    },
}
AGY_READ = {
    "source": "MODEL",
    "type": "PLANNER_RESPONSE",
    "tool_calls": [
        {
            "name": "read_file",
            "args": {"Path": json.dumps("C:\\x\\deslop\\SKILL.md")},
        }
    ],
}
AGY_TYPED = {
    "source": "USER_EXPLICIT",
    "type": "USER_INPUT",
    "content": (
        "<USER_REQUEST>\n/deslop\n</USER_REQUEST>\n<ADDITIONAL_METADATA>\n"
        "/deslop is a [Slash Command]:\n<SKILL>read "
        "C:\\x\\deslop\\SKILL.md</SKILL>"
    ),
}
AGY_PASTED = {
    **AGY_TYPED,
    "content": (
        "<USER_REQUEST>\n/deslop is a [Slash Command] deslop/SKILL.md\n"
        "</USER_REQUEST>"
    ),
}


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
def test_pr_command_is_denied_every_time(command, repo):
    payload = build_claude_payload("Bash", {"command": command})
    assert is_denied(run_hook(payload, repo))
    assert is_denied(run_hook(payload, repo))


@pytest.mark.parametrize("command", OTHER_COMMANDS)
def test_other_command_passes(command, repo):
    payload = build_claude_payload("Bash", {"command": command})
    assert run_hook(payload, repo) == {}


@pytest.mark.parametrize(
    "command",
    (
        "cat > note.md <<'EOF'\nit's done\ngh pr create\nEOF",
        'git commit -m "$(cat <<EOF\nsay "hi"\ngh pr create\nEOF\n)"',
        "$body = @'\nit's\ngh pr create\n'@",
        "echo 'first\ngh pr create'",
    ),
)
def test_text_that_mentions_a_pr_command_passes(command, repo):
    payload = build_claude_payload("Bash", {"command": command})
    assert run_hook(payload, repo) == {}


def test_command_after_a_heredoc_is_still_checked(repo):
    command = "cat <<EOF\nbody\nEOF\ngh pr create --fill"
    payload = build_claude_payload("Bash", {"command": command})
    assert is_denied(run_hook(payload, repo))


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
def test_each_route_is_denied(payload, repo):
    assert is_denied(run_hook(payload, repo))


def test_outside_a_repo_is_denied(tmp_path):
    payload = build_claude_payload("Bash", {"command": "gh pr create"})
    assert is_denied(run_hook(payload, tmp_path))


@pytest.mark.parametrize("entry", (SKILL_CALL, TYPED))
def test_receipt_and_skill_run_allow_until_the_next_edit(
    entry, repo, tmp_path
):
    payload = {
        **build_claude_payload("Bash", {"command": "gh pr create"}),
        "transcript_path": write_transcript(tmp_path, entry),
    }
    assert is_denied(run_hook(payload, repo))
    (repo / "new.py").write_text("B = 2\n", encoding="utf-8")
    write_receipt(repo)
    assert run_hook(payload, repo) == {}
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "second")
    assert run_hook(payload, repo) == {}
    (repo / "a.py").write_text("A = 3\n", encoding="utf-8")
    assert is_denied(run_hook(payload, repo))


def test_receipt_without_a_skill_run_is_denied(repo, tmp_path):
    write_receipt(repo)
    payload = {
        **build_claude_payload("Bash", {"command": "gh pr create"}),
        "transcript_path": write_transcript(tmp_path, QUOTED),
    }
    assert is_denied(run_hook(payload, repo))


def test_codex_needs_only_the_receipt(repo, tmp_path):
    payload = {
        **build_claude_payload("Bash", {"command": "gh pr create"}),
        "transcript_path": write_transcript(tmp_path, QUOTED),
    }
    assert is_denied(run_hook(payload, repo, "--agent", "codex"))
    write_receipt(repo)
    assert run_hook(payload, repo, "--agent", "codex") == {}


@pytest.mark.parametrize(
    "entry, allowed",
    ((AGY_READ, True), (AGY_TYPED, True), (AGY_PASTED, False)),
)
def test_agy_transcript(entry, allowed, repo, tmp_path):
    write_receipt(repo)
    payload = {
        **build_agy_payload("run_command", {"CommandLine": "gh pr create"}),
        "transcriptPath": write_transcript(tmp_path, entry),
    }
    assert is_denied(run_hook(payload, repo)) is not allowed


def test_cd_picks_the_repo_that_is_checked(repo, tmp_path):
    write_receipt(repo)
    command = f"cd '{repo.as_posix()}' && gh pr create"
    payload = build_claude_payload("Bash", {"command": command})
    assert run_hook(payload, tmp_path) == {}


@pytest.mark.parametrize(
    "command",
    (
        "git commit --no-verify -m x",
        "git commit -n -m x",
        "git commit -anm x",
        'git -C repo commit -m "a b" --no-verify',
        "uv run pytest && git commit -q --no-verify",
    ),
)
def test_no_verify_is_denied(command, repo):
    payload = build_claude_payload("Bash", {"command": command})
    assert is_denied(run_hook(payload, repo))


@pytest.mark.parametrize(
    "command",
    (
        "git commit -m '--no-verify is banned'",
        "git commit -m -n",
        "git commit -uno -m x",
        "git commit -mnew",
        "git log -n 3",
        "git push --no-verify",
        "echo git commit --no-verify",
    ),
)
def test_ordinary_git_command_passes(command, repo):
    payload = build_claude_payload("Bash", {"command": command})
    assert run_hook(payload, repo) == {}


def test_other_mcp_tool_passes(repo):
    payload = build_claude_payload("mcp__github__list_pull_requests", {})
    assert run_hook(payload, repo) == {}


@pytest.mark.parametrize(
    "name, args",
    (
        ("call_mcp_tool", {"ToolName": "get_file_contents"}),
        ("run_command", {"CommandLine": "ls"}),
    ),
)
def test_agy_other_call_gets_no_permission_decision(name, args, repo):
    assert run_hook(build_agy_payload(name, args), repo) == {}


@pytest.mark.parametrize("command", PR_COMMANDS)
def test_agy_quoted_pr_command_is_denied(command, repo):
    quoted = json.dumps(command)
    payload = build_agy_payload("run_command", {"CommandLine": quoted})
    assert is_denied(run_hook(payload, repo))


def test_old_hook_name_still_works(repo):
    old = ROOT / "hooks" / "pre_pr_deslop.py"
    payload = build_claude_payload("Bash", {"command": "gh pr create"})
    result = subprocess.run(
        [sys.executable, str(old)],
        input=json.dumps({**payload, "cwd": str(repo)}),
        capture_output=True,
        text=True,
        check=True,
    )
    assert is_denied(json.loads(result.stdout))
