"""Check which files and tests the git hooks pick."""

import importlib.util
import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/check_changed.py"
spec = importlib.util.spec_from_file_location("check_changed", SCRIPT)
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)


@pytest.fixture
def repo(tmp_path):
    def git(*args):
        done = subprocess.run(
            ["git", *args],
            cwd=tmp_path,
            check=True,
            capture_output=True,
            text=True,
        )
        return done.stdout.strip()

    git("init", "-q", "-b", "main")
    git("config", "user.email", "test@example.org")
    git("config", "user.name", "Test")
    git("config", "commit.gpgsign", "false")
    files = {
        "lib/leaf.py": "x = 1",
        "lib/caller.py": "import leaf",
        "lib/alone.py": "y = 1",
        "tests/test_caller.py": "import caller",
        "tests/test_notes.py": "PATH = 'notes.md'",
    }
    for name, text in files.items():
        path = tmp_path / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(text, encoding="utf-8")
    git("add", "-A")
    git("commit", "-qm", "baseline")
    return tmp_path, git


@pytest.mark.parametrize(
    ("changed", "expected"),
    [
        ({"lib/leaf.py"}, ["tests/test_caller.py"]),
        ({"docs/notes.md"}, ["tests/test_notes.py"]),
        ({"tests/test_notes.py"}, ["tests/test_notes.py"]),
        ({"lib/alone.py"}, []),
        ({"pyproject.toml"}, None),
    ],
)
def test_selects_related_tests(repo, changed, expected):
    assert checks.select_tests(changed, repo[0]) == expected


def test_push_lists_only_the_pushed_commits(repo):
    root, git = repo
    before = git("rev-parse", "HEAD")
    (root / "lib/alone.py").write_text("y = 2", encoding="utf-8")
    git("commit", "-qam", "change")
    head = git("rev-parse", "HEAD")
    line = f"refs/heads/main {head} refs/heads/main {before}"
    assert checks.list_pushed([line], root) == {"lib/alone.py"}
    git("update-ref", "refs/remotes/origin/main", before)
    new = f"refs/heads/b {head} refs/heads/b {checks.ZERO}"
    assert checks.list_pushed([new], root) == {"lib/alone.py"}
    gone = f"(delete) {checks.ZERO} refs/heads/b {head}"
    assert checks.list_pushed([gone], root) == set()


@pytest.mark.parametrize(
    "args", [["-am", "bad"], ["-m", "bad", "lib/alone.py"]]
)
def test_hook_checks_what_git_is_about_to_commit(repo, args):
    root, git = repo
    for name in (".githooks/pre-commit", "scripts/check_changed.py"):
        (root / name).parent.mkdir(exist_ok=True)
        shutil.copy(SCRIPT.parents[1] / name, root / name)
    git("config", "core.hooksPath", ".githooks")
    # Another staged file must not stand in for the ones being committed.
    (root / "lib/leaf.py").write_text("x = 2\n", encoding="utf-8")
    git("add", "lib/leaf.py")
    (root / "lib/alone.py").write_text("import os\n", encoding="utf-8")
    done = subprocess.run(
        ["git", "commit", *args], cwd=root, capture_output=True, text=True
    )
    assert done.returncode != 0
    assert "F401" in done.stdout + done.stderr
