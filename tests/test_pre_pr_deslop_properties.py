"""Randomized property tests for the pre-PR deslop hook and its setup."""

import importlib.util
import json
import random
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

spec = importlib.util.spec_from_file_location(
    "pre_pr_deslop", ROOT / "hooks" / "pre_pr_deslop.py"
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


def read_setup_program():
    text = (ROOT / "cli" / "setup.sh").read_text(encoding="utf-8")
    blocks = re.findall(r"<<'PY'\n(.*?)\nPY\n", text, re.DOTALL)
    (program,) = [b for b in blocks if "ensure_command_hooks" in b]
    return program


def register(tmp_path, settings):
    agy = tmp_path / "hooks.json"
    claude = tmp_path / "settings.json"
    claude.write_text(json.dumps(settings), encoding="utf-8")
    subprocess.run(
        [sys.executable, "-", str(agy), str(claude), str(ROOT)],
        input=read_setup_program(),
        encoding="utf-8",
        check=True,
        capture_output=True,
    )
    return json.loads(claude.read_text(encoding="utf-8"))


def command_hook(command):
    return {"type": "command", "command": command, "timeout": 5}


def build_prior_settings(rng):
    """A fresh or older install, mixed with unrelated user hooks."""
    entries = []
    if rng.random() < 0.7:
        ours = [
            command_hook("python3 /old/pre_pr_deslop.py"),
            command_hook("python3 /old/pre_commit_check.py"),
        ]
        entries.append({"matcher": "Bash", "hooks": ours})
    for index in range(rng.randrange(3)):
        matcher = rng.choice(("Read", "Write", "mcp__other__.*"))
        hooks = [command_hook(f"user{index}.sh")]
        entries.append({"matcher": matcher, "hooks": hooks})
    rng.shuffle(entries)
    return {"hooks": {"PreToolUse": entries}} if entries else {}


def list_hooks(settings):
    return [
        (entry["matcher"], hook_["command"])
        for entry in settings["hooks"]["PreToolUse"]
        for hook_ in entry["hooks"]
    ]


def test_registration_is_idempotent_and_has_no_duplicates(tmp_path):
    rng = random.Random(2)
    for _ in range(25):
        prior = build_prior_settings(rng)
        once = register(tmp_path, prior)
        assert register(tmp_path, once) == once, prior

        found = list_hooks(once)
        managed = sorted(
            (matcher, Path(command.strip("'").split()[-1].strip("'")).name)
            for matcher, command in found
            if "/old/" in command or "pre_" in command
        )
        assert managed == [
            ("Bash|PowerShell", "pre_commit_check.py"),
            ("Bash|PowerShell", "pre_pr_deslop.py"),
            ("mcp__.*create_pull_request", "pre_pr_deslop.py"),
        ], prior
        if prior:
            user = [h for h in list_hooks(prior) if h[1].startswith("user")]
            assert all(h in found for h in user), prior
