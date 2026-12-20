"""Tests for task_check.py, the TaskCompleted hook."""

import json
import sys
from pathlib import Path

import pytest
from test_edit_and_done_hooks import git, run_hook

# check.py fails while a file named "broken" exists.
CHECK_SCRIPT = (
    'import pathlib\nimport sys\n\nsys.exit(pathlib.Path("broken").exists())\n'
)
PASS_COMMAND = f'"{Path(sys.executable).as_posix()}" check.py'


@pytest.fixture
def repo(tmp_path):
    path = tmp_path / "repo"
    path.mkdir()
    git(path, "init", "-q", "-b", "main")
    git(path, "config", "user.name", "Test")
    git(path, "config", "user.email", "test@example.com")
    (path / "check.py").write_text(CHECK_SCRIPT, encoding="utf-8")
    (path / "pyproject.toml").write_text(
        f"[tool.agent-hooks]\ndone_test_command = '{PASS_COMMAND}'\n",
        encoding="utf-8",
    )
    git(path, "add", "-A")
    git(path, "commit", "-qm", "first")
    return path


def finish_task(cwd):
    return run_hook("task_check.py", {"cwd": str(cwd)})


def state_file(repo):
    return repo / ".git" / "agent-done-check.json"


def change_python_file(repo):
    (repo / "new.py").write_text("A = 1\n", encoding="utf-8")


def test_failing_check_blocks_with_exit_code_2(repo):
    change_python_file(repo)
    (repo / "broken").write_text("", encoding="utf-8")
    result = finish_task(repo)
    assert result.returncode == 2
    assert "check.py" in result.stderr


def test_passing_check_lets_the_task_finish(repo):
    change_python_file(repo)
    assert finish_task(repo).returncode == 0


def test_changed_non_python_file_still_runs_the_test_command(repo):
    (repo / "broken").write_text("", encoding="utf-8")
    result = finish_task(repo)
    assert result.returncode == 2
    assert "check.py" in result.stderr


def test_outside_a_repo_lets_the_task_finish(tmp_path):
    assert finish_task(tmp_path).returncode == 0


def test_empty_payload_lets_the_task_finish():
    assert run_hook("task_check.py", {}).returncode == 0


def test_never_writes_the_pass_state(repo):
    change_python_file(repo)
    finish_task(repo)  # Passes.
    assert not state_file(repo).exists()
    (repo / "broken").write_text("", encoding="utf-8")
    finish_task(repo)  # Fails.
    assert not state_file(repo).exists()


def test_stop_hook_still_sees_the_change_after_a_task_passes(repo):
    change_python_file(repo)
    assert finish_task(repo).returncode == 0
    (repo / "broken").write_text("", encoding="utf-8")
    result = run_hook("done_check.py", {"cwd": str(repo)})
    assert json.loads(result.stdout)["decision"] == "block"
