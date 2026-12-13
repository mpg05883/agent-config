"""Randomized property tests for the pre-shell hook and registration."""

import importlib.util
import json
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

spec = importlib.util.spec_from_file_location(
    "pre_shell", ROOT / "hooks" / "pre_shell.py"
)
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)

ENV_PREFIXES = ("", "A=1 ", "GH_TOKEN=x PYTHONUTF8=1 ", "& ")
CREATES = (
    "gh pr create",
    "gh.exe pr create",
    "python gh_pr.py create",
    "python3 -u /a/gh_pr.py --repo o/r create",
    'py -3 "C:\\a b\\gh_pr.py" create',
    "uv run python gh_pr.py --repo=o/r create",
    '"C:\\Program Files\\py\\python.exe" gh_pr.py create',
)
ARGS = ("", " --fill", " --title 'a; b && c'", ' --body "x | y\nz"')
OTHERS = ("git push", "cd repo", "uv run pytest -q", "echo 'a && b'")
JOINS = (" && ", "; ", "\n", " || ", " | ")


def build_command(rng, middle):
    parts = [rng.choice(OTHERS) for _ in range(rng.randrange(3))]
    parts.insert(rng.randrange(len(parts) + 1), middle)
    command = parts[0]
    for part in parts[1:]:
        command += rng.choice(JOINS) + part
    return command


def test_create_segment_is_found_among_other_segments():
    rng = random.Random(0)
    for _ in range(3000):
        create = (
            rng.choice(ENV_PREFIXES) + rng.choice(CREATES) + rng.choice(ARGS)
        )
        command = build_command(rng, create)
        assert hook.is_pr_create_command(command), command


def test_quoted_mention_is_not_a_create():
    rng = random.Random(1)
    for _ in range(3000):
        mention = rng.choice(JOINS) + rng.choice(CREATES[:4])
        quote = rng.choice(("'", '"'))
        head = rng.choice(("echo ", "git commit -m ", "rg "))
        command = build_command(rng, f"{head}{quote}see{mention} now{quote}")
        assert not hook.is_pr_create_command(command), command


def register(home):
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "register_hooks.py"),
            "--home",
            str(home),
            "--agents-dir",
            str(ROOT),
        ],
        check=True,
        capture_output=True,
    )


def command_hook(command):
    return {"type": "command", "command": command, "timeout": 5}


def build_prior_settings(rng):
    """A fresh or older install, mixed with unrelated user hooks."""
    entries = []
    if rng.random() < 0.7:
        ours = [
            command_hook("python3 /old/.agents/hooks/pre_pr_deslop.py"),
            command_hook("python /old/.agents/hooks/pre_commit_check.py"),
        ]
        matcher = rng.choice(("Bash", "Bash|PowerShell"))
        entries.append({"matcher": matcher, "hooks": ours})
    for index in range(rng.randrange(3)):
        matcher = rng.choice(("Read", "Bash|PowerShell", "mcp__other__.*"))
        name = rng.choice(("run.sh", "me/hooks/post_edit.py"))
        hooks = [command_hook(f"user{index}/{name}")]
        entries.append({"matcher": matcher, "hooks": hooks})
    rng.shuffle(entries)
    return {"hooks": {"PreToolUse": entries}} if entries else {}


def list_commands(settings, event="PreToolUse"):
    return [
        hook_["command"]
        for entry in settings["hooks"].get(event, [])
        for hook_ in entry["hooks"]
    ]


def test_registration_replaces_old_entries_and_keeps_others(tmp_path):
    rng = random.Random(2)
    claude = tmp_path / ".claude" / "settings.json"
    claude.parent.mkdir()
    for _ in range(25):
        prior = build_prior_settings(rng)
        claude.write_text(json.dumps(prior), encoding="utf-8")
        register(tmp_path)
        once = claude.read_text(encoding="utf-8")
        register(tmp_path)
        assert claude.read_text(encoding="utf-8") == once, prior

        found = list_commands(json.loads(once))
        assert not [c for c in found if "/old/" in c], prior
        assert sum("pre_shell.py" in c for c in found) == 2, prior
        if prior:
            users = [c for c in list_commands(prior) if c.startswith("user")]
            assert all(c in found for c in users), prior


def test_agy_and_codex_old_entries_are_replaced(tmp_path):
    agy = tmp_path / ".gemini" / "config" / "hooks.json"
    agy.parent.mkdir(parents=True)
    agy.write_text(
        json.dumps({"python-quality": {}, "pre-pr-deslop": {}, "mine": {}}),
        encoding="utf-8",
    )
    codex = tmp_path / ".codex" / "hooks.json"
    codex.parent.mkdir()
    codex.write_text('{"hooks": {}}', encoding="utf-8")
    register(tmp_path)
    assert set(json.loads(agy.read_text(encoding="utf-8"))) == {
        "mine",
        "agent-hooks",
    }
    events = json.loads(codex.read_text(encoding="utf-8"))["hooks"]
    assert set(events) == {
        "SessionStart",
        "UserPromptSubmit",
        "PreToolUse",
        "PostToolUse",
        "Stop",
    }
    assert all(
        "--agent codex" in command
        for event in events
        for command in list_commands({"hooks": events}, event)
    )


def test_invalid_config_is_left_alone(tmp_path):
    claude = tmp_path / ".claude" / "settings.json"
    claude.parent.mkdir()
    claude.write_text("{not json", encoding="utf-8")
    register(tmp_path)
    assert claude.read_text(encoding="utf-8") == "{not json"
