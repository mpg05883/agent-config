"""Randomized state-machine tests for the deslop receipt and Stop hook."""

import json
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECEIPT = ROOT / "hooks" / "deslop_receipt.py"
DONE = ROOT / "hooks" / "done_check.py"
NAMES = ("a.py", "b.txt", "sub/c d.py")


def git(repo, *args):
    subprocess.run(
        ["git", "-C", str(repo), *args], check=True, capture_output=True
    )


def make_repo(path):
    path.mkdir()
    git(path, "init", "-q", "-b", "main")
    git(path, "config", "user.name", "Test")
    git(path, "config", "user.email", "test@example.com")
    git(path, "config", "core.autocrlf", "false")
    (path / "a.py").write_text("A = 1\n", encoding="utf-8")
    git(path, "add", "a.py")
    git(path, "commit", "-qm", "first")
    return path


def read_files(repo):
    return {
        name: (repo / name).read_bytes()
        for name in NAMES
        if (repo / name).is_file()
    }


def receipt(repo, *args):
    return subprocess.run(
        [sys.executable, str(RECEIPT), *args, str(repo)],
        capture_output=True,
    ).returncode


def test_receipt_matches_exactly_the_recorded_content(tmp_path):
    rng = random.Random(0)
    repo = make_repo(tmp_path / "repo")
    recorded = None
    trace = []
    for _ in range(80):
        step = rng.choice(
            ("write", "write", "delete", "add", "commit", "record")
        )
        name = rng.choice(NAMES)
        trace.append((step, name))
        if step == "write":
            (repo / name).parent.mkdir(exist_ok=True)
            # Same size on purpose, so only the content differs.
            (repo / name).write_bytes(b"X = %d\n" % rng.randrange(3))
        elif step == "delete":
            (repo / name).unlink(missing_ok=True)
        elif step == "add":
            git(repo, "add", "--all")
        elif step == "commit":
            git(repo, "add", "--all")
            git(repo, "commit", "-qm", "step", "--allow-empty")
        else:
            assert receipt(repo) == 0, trace
            recorded = read_files(repo)
        expected = 0 if read_files(repo) == recorded else 1
        assert receipt(repo, "--check") == expected, trace


def stop(repo, active):
    result = subprocess.run(
        [sys.executable, str(DONE)],
        input=json.dumps({"cwd": str(repo), "stop_hook_active": active}),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return json.loads(result.stdout) if result.stdout.strip() else {}


def test_stop_reports_broken_files_and_blocks_at_most_three_times(tmp_path):
    rng = random.Random(1)
    repo = make_repo(tmp_path / "repo")
    (repo / "pyproject.toml").write_text(
        "[tool.agent-hooks]\n"
        'done_test_command = "git diff --no-index --quiet ok.txt state.txt"\n',
        encoding="utf-8",
    )
    (repo / "ok.txt").write_text("ok\n", encoding="utf-8")
    (repo / "state.txt").write_text("ok\n", encoding="utf-8")
    blocks = 0
    trace = []
    for turn in range(60):
        broken = rng.random() < 0.8
        active = rng.random() < 0.85
        trace.append((broken, active))
        text = f"bad {turn}\n" if broken else "ok\n"
        (repo / "state.txt").write_text(text, encoding="utf-8")
        # a.py changes so the test command also runs on a passing turn.
        (repo / "a.py").write_text(f"A = {turn + 10}\n", encoding="utf-8")
        out = stop(repo, active)
        if not active:
            blocks = 0
        if not broken:
            assert out == {}, trace
            blocks = 0
        elif out.get("decision") == "block":
            blocks += 1
            assert blocks <= 3, trace
        else:
            assert "systemMessage" in out, trace
            assert blocks == 3, trace
            blocks = 0
