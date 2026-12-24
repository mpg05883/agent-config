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


@pytest.mark.parametrize(
    "tool, command",
    (
        ("Bash", "# don't forget\ngh pr create --fill"),
        ("Bash", "gh pr \\\ncreate --fill"),
        ("Bash", "echo it\\'s && gh pr create"),
        ("Bash", "url=$(gh pr create --fill)"),
        ("Bash", 'echo "url: $(gh pr create --fill)"'),
        ("Bash", "url=`gh pr create --fill`"),
        ("Bash", "(gh pr create --fill)"),
        ("Bash", "if true; then gh pr create; fi"),
        ("Bash", "{ gh pr create; }"),
        ("Bash", "! gh pr create"),
        ("Bash", "sleep 1 & gh pr create"),
        ("Bash", 'GH_TOKEN="a b" gh pr create'),
        ("PowerShell", "$url = gh pr create --fill"),
        ("PowerShell", "if ($true) {gh pr create}"),
        ("PowerShell", "<# don't #>\ngh pr create"),
        ("PowerShell", "gh pr `\ncreate"),
        ("Bash", "# don't\ngit commit -n -m x"),
        ("Bash", "git commit -m x \\\n --no-verify"),
        ("PowerShell", "git commit -m x `\n --no-verify"),
        ("Bash", "git commit -m x `\n --no-verify"),
        ("PowerShell", 'cd "C:\\repo\\"; git commit -n -m x'),
        ("Bash", 'cd "C:\\repo\\"; git commit -n -m x'),
        ("Bash", "git commit -m x 2>&1 --no-verify"),
        ("Bash", "if true; then git commit -n -m x; fi"),
    ),
)
def test_shell_syntax_does_not_hide_a_gated_command(tool, command, repo):
    payload = build_claude_payload(tool, {"command": command})
    assert is_denied(run_hook(payload, repo))


@pytest.mark.parametrize(
    "tool, command",
    (
        ("Bash", "git status # then: gh pr create"),
        ("Bash", "echo '$(gh pr create)'"),
        ("Bash", 'git commit -m "say \\"a; gh pr create\\""'),
        ("Bash", "git commit -m x # -n"),
        ("PowerShell", 'git commit -m "use `"; gh pr create`" later"'),
    ),
)
def test_shell_text_that_does_not_run_passes(tool, command, repo):
    payload = build_claude_payload(tool, {"command": command})
    assert run_hook(payload, repo) == {}


def spell_for_git_bash(path):
    """Return path the way Git Bash writes it, /c/... on Windows."""
    posix = path.as_posix()
    if path.drive:
        return f"/{path.drive[0].lower()}{posix[2:]}"
    return posix


@pytest.mark.parametrize("spell", (spell_for_git_bash, lambda _: '"$TARGET"'))
def test_cd_spellings_pick_the_repo_that_is_checked(
    spell, repo, tmp_path, monkeypatch
):
    monkeypatch.setenv("TARGET", str(repo))
    write_receipt(repo)
    command = f"cd {spell(repo)} && gh pr create"
    payload = build_claude_payload("Bash", {"command": command})
    assert run_hook(payload, tmp_path) == {}


def test_cd_that_cannot_be_followed_is_denied(repo):
    write_receipt(repo)
    command = 'cd "$NOT_SET_ANYWHERE" && gh pr create'
    payload = build_claude_payload("Bash", {"command": command})
    reason = run_hook(payload, repo)["hookSpecificOutput"]
    assert "$NOT_SET_ANYWHERE" in reason["permissionDecisionReason"]


def test_cd_in_a_subshell_does_not_move_the_check(repo, tmp_path):
    write_receipt(repo)
    command = f"(cd '{tmp_path.as_posix()}') && gh pr create"
    payload = build_claude_payload("Bash", {"command": command})
    assert run_hook(payload, repo) == {}


def test_denial_names_the_checked_folder(repo):
    payload = build_claude_payload("Bash", {"command": "gh pr create"})
    reason = run_hook(payload, repo)["hookSpecificOutput"]
    assert str(repo) in reason["permissionDecisionReason"]


@pytest.fixture
def handoff_repo(repo):
    """A repo on a branch with a committed handoff note and a receipt."""
    git(repo, "checkout", "-qb", "feat")
    (repo / "notes").mkdir()
    (repo / "notes" / "My-HandOff.MD").write_text("x\n", encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "note")
    write_receipt(repo)
    return repo


def run_codex_pr(command, repo, tool="Bash"):
    """Run a PR command where only the receipt is needed to open it."""
    payload = build_claude_payload(tool, {"command": command})
    return run_hook(payload, repo, "--agent", "codex")


@pytest.mark.parametrize(
    "command",
    (
        "gh pr create --base main",
        "gh pr create --base=main --fill",
        'gh pr create -B "main"',
        "gh pr create -Bmain",
        "gh pr create --fill",
        'gh pr create --base "$BASE"',
        'gh pr create --body "--base dev" --base main',
        "python gh_pr.py create --title t",
        "gh pr create --base dev && gh pr create --base main",
    ),
)
def test_pr_into_main_with_a_handoff_note_is_denied(command, handoff_repo):
    output = run_codex_pr(command, handoff_repo)
    assert is_denied(output)
    reason = output["hookSpecificOutput"]["permissionDecisionReason"]
    assert "notes/My-HandOff.MD" in reason


@pytest.mark.parametrize(
    "command",
    (
        "gh pr create --base dev",
        "gh pr create -B release --fill",
        "python gh_pr.py create --base=dev --title t",
    ),
)
def test_pr_into_another_branch_keeps_the_note(command, handoff_repo):
    assert run_codex_pr(command, handoff_repo) == {}


@pytest.mark.parametrize(
    "command",
    (
        "gh pr create \\\n  --base dev --fill",
        "gh pr create `\n  --base dev --fill",
        "gh pr create \\\r\n  -B dev",
        "gh pr create --head feat \\\n  --base dev",
        "python gh_pr.py create \\\n  --base dev",
        "python gh_pr.py create `\n  --base dev",
    ),
)
def test_multiline_pr_into_another_branch_keeps_the_note(
    command, handoff_repo
):
    assert run_codex_pr(command, handoff_repo) == {}


@pytest.mark.parametrize(
    "command",
    (
        "gh pr create \\\n  --base main",
        "gh pr create `\n  --fill",
        "gh pr create --base dev; gh pr create --fill",
        "cd \\\ngh pr create --fill",
    ),
)
def test_multiline_pr_into_main_is_still_denied(command, handoff_repo):
    assert is_denied(run_codex_pr(command, handoff_repo))


def test_default_branch_is_the_base_when_none_is_given(handoff_repo):
    git(
        handoff_repo,
        "symbolic-ref",
        "refs/remotes/origin/HEAD",
        "refs/remotes/origin/dev",
    )
    assert run_codex_pr("gh pr create", handoff_repo) == {}


@pytest.mark.parametrize(
    "tool, args, denied",
    (
        ("mcp__github__create_pull_request", {"base": "main"}, True),
        ("mcp__github__create_pull_request", {"base": "dev"}, False),
        (
            "call_mcp_tool",
            {
                "ServerName": "mcp",
                "ToolName": "create_pull_request",
                "Arguments": '{"base": "dev"}',
            },
            False,
        ),
    ),
)
def test_mcp_pr_base_decides(tool, args, denied, handoff_repo):
    payload = build_claude_payload(tool, args)
    output = run_hook(payload, handoff_repo, "--agent", "codex")
    assert is_denied(output) is denied


def test_removing_the_note_must_be_committed(handoff_repo):
    git(handoff_repo, "rm", "-qr", "notes")
    write_receipt(handoff_repo)
    command = "gh pr create --base main"
    assert is_denied(run_codex_pr(command, handoff_repo))
    git(handoff_repo, "commit", "-qm", "drop note")
    assert run_codex_pr(command, handoff_repo) == {}


def test_pushed_head_branch_is_checked(handoff_repo):
    git(handoff_repo, "update-ref", "refs/remotes/origin/feat", "HEAD")
    git(handoff_repo, "checkout", "-q", "-")
    write_receipt(handoff_repo)
    command = "gh pr create --base main --head me:feat"
    assert is_denied(run_codex_pr(command, handoff_repo))


@pytest.mark.parametrize(
    "name", ("skills/handoff/SKILL.md", "handoff.txt", "hand-off.md")
)
def test_only_md_files_named_handoff_count(name, repo):
    (repo / name).parent.mkdir(parents=True, exist_ok=True)
    (repo / name).write_text("x\n", encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "file")
    write_receipt(repo)
    assert run_codex_pr("gh pr create --base main", repo) == {}


def test_agy_quoted_mcp_base_is_decoded(handoff_repo):
    args = {"base": '"main"', "head": '"feat"'}
    payload = build_agy_payload("mcp_github_create_pull_request", args)
    assert "handoff gate" in run_hook(payload, handoff_repo)["reason"]


def test_removal_that_is_not_pushed_is_denied(handoff_repo):
    git(handoff_repo, "update-ref", "refs/remotes/origin/feat", "HEAD")
    git(handoff_repo, "rm", "-qr", "notes")
    git(handoff_repo, "commit", "-qm", "drop note")
    write_receipt(handoff_repo)
    command = "gh pr create --base main"
    assert is_denied(run_codex_pr(command, handoff_repo))


@pytest.mark.parametrize(
    ("command", "denied"),
    (
        ("git clean -fdx", True),
        ("git clean -fdX", True),
        ("git clean -f -x", True),
        ("git -C sub clean -X -f", True),
        ("git status && git clean -fdx", True),
        ("git clean -fd", False),
        ("git clean -fd -e -x", False),
        ("git clean -fd -- -x", False),
        ("echo git clean -fdx", False),
    ),
)
def test_git_clean_ignored_files_is_denied(command, denied, repo):
    agy = run_hook(
        build_agy_payload("run_command", {"CommandLine": command}), repo
    )
    codex = run_hook(
        build_claude_payload("Bash", {"command": command}),
        repo,
        "--agent",
        "codex",
    )
    assert (agy.get("decision") == "deny") is denied
    assert is_denied(codex) is denied
