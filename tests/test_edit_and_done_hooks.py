"""Tests for post_edit.py, done_check.py and setup.sh --hooks-only."""

import importlib.util
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest
from test_sync import BASH

ROOT = Path(__file__).resolve().parents[1]
LONG_LINE = 'A = "' + "x" * 90 + '"\n'
PASS_COMMAND = f'"{Path(sys.executable).as_posix()}" check.py'


def load_hook(name):
    """Import a hook module to test its functions directly."""
    spec = importlib.util.spec_from_file_location(
        name, ROOT / "hooks" / f"{name}.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_hook(script, payload):
    result = subprocess.run(
        [sys.executable, str(ROOT / "hooks" / script)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return result


def git(repo, *args):
    subprocess.run(
        ["git", "-C", str(repo), *args], check=True, capture_output=True
    )


@pytest.fixture
def repo(tmp_path):
    path = tmp_path / "repo"
    path.mkdir()
    git(path, "init", "-q", "-b", "main")
    git(path, "config", "user.name", "Test")
    git(path, "config", "user.email", "test@example.com")
    # check.py fails while a file named "broken" exists.
    (path / "check.py").write_text(
        "import pathlib\nimport sys\n\n"
        'sys.exit(pathlib.Path("broken").exists())\n',
        encoding="utf-8",
    )
    (path / "pyproject.toml").write_text(
        f"[tool.agent-hooks]\ndone_test_command = '{PASS_COMMAND}'\n",
        encoding="utf-8",
    )
    git(path, "add", "-A")
    git(path, "commit", "-qm", "first")
    return path


@pytest.mark.parametrize(
    "build_payload",
    (
        lambda p: {"tool_input": {"file_path": str(p)}},
        lambda p: {"tool_input": {"command": f"*** Update File: {p.name}"}},
        lambda p: {"toolCall": {"args": {"Path": json.dumps(str(p))}}},
    ),
    ids=("claude", "codex", "agy"),
)
def test_long_line_is_reported_by_each_agent(build_payload, tmp_path):
    target = tmp_path / "long.py"
    target.write_text(LONG_LINE, encoding="utf-8")
    payload = {**build_payload(target), "cwd": str(tmp_path)}
    result = run_hook("post_edit.py", payload)
    assert "E501" in result.stdout + result.stderr


def test_files_under_data_are_left_alone(tmp_path):
    target = tmp_path / "data" / "raw.py"
    target.parent.mkdir()
    target.write_text("A=1\n", encoding="utf-8")
    payload = {"cwd": str(tmp_path), "tool_input": {"file_path": str(target)}}
    run_hook("post_edit.py", payload)
    assert target.read_text(encoding="utf-8") == "A=1\n"


def stop(repo, continuing=False):
    payload = {"cwd": str(repo), "stop_hook_active": continuing}
    result = run_hook("done_check.py", payload)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout) if result.stdout.strip() else {}


def test_clean_repo_stops_quietly(repo):
    assert stop(repo) == {}


def test_failure_goes_back_three_times_then_tells_the_user(repo):
    (repo / "new.py").write_text("import os\n", encoding="utf-8")
    for continuing in (False, True, True):
        assert stop(repo, continuing)["decision"] == "block"
    assert "new.py" in stop(repo, True)["systemMessage"]
    assert stop(repo)["decision"] == "block"


def test_pass_ends_the_set_until_the_next_change(repo):
    (repo / "new.py").write_text("import os\n", encoding="utf-8")
    assert stop(repo)["decision"] == "block"
    (repo / "new.py").write_text("A = 1\n", encoding="utf-8")
    assert stop(repo, True) == {}
    assert stop(repo) == {}  # Nothing changed since the pass.
    (repo / "broken").write_text("", encoding="utf-8")
    assert "check.py" in stop(repo)["reason"]  # A non-.py change runs tests.


def test_agy_gets_one_report_turn_then_nothing(repo):
    (repo / "new.py").write_text("import os\n", encoding="utf-8")
    payload = {
        "workspacePaths": [str(repo)],
        "executionNum": 1,
        "terminationReason": "NO_TOOL_CALL",
    }
    outputs = []
    for index in range(5):
        result = run_hook(
            "done_check.py", {**payload, "continuationActive": index > 0}
        )
        outputs.append(result.stdout)
    assert all('"continue"' in out for out in outputs[:4])
    assert "Stop fixing" in outputs[3]
    assert outputs[4] == ""


def test_agy_cancel_is_not_checked(repo):
    (repo / "new.py").write_text("import os\n", encoding="utf-8")
    payload = {
        "workspacePaths": [str(repo)],
        "terminationReason": "USER_CANCELED",
    }
    assert run_hook("done_check.py", payload).stdout == ""


@pytest.mark.skipif(BASH is None, reason="No runnable bash found")
def test_hooks_only_touches_only_hook_files(tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    agents = tmp_path / "agents"
    for name in ("cli/setup.sh", "scripts/register_hooks.py"):
        (agents / name).parent.mkdir(parents=True, exist_ok=True)
        (agents / name).write_bytes((ROOT / name).read_bytes())
    env = {**os.environ, "HOME": home.as_posix()}
    env["AGENTS_DIR"] = agents.as_posix()
    subprocess.run(
        [BASH, (agents / "cli" / "setup.sh").as_posix(), "--hooks-only"],
        check=True,
        capture_output=True,
        env=env,
    )
    written = sorted(
        p.relative_to(home).as_posix() for p in home.rglob("*") if p.is_file()
    )
    assert written == [
        ".claude/settings.json",
        ".codex/hooks.json",
        ".gemini/config/hooks.json",
    ]


def test_hung_test_command_is_killed_and_reported(repo, monkeypatch):
    done_check = load_hook("done_check")
    monkeypatch.setattr(done_check, "TEST_TIMEOUT", 2)
    sleeper = f'"{Path(sys.executable).as_posix()}" -c "import time; '
    sleeper += 'time.sleep(60)"'
    monkeypatch.setattr(done_check, "read_test_command", lambda _: sleeper)
    started = time.monotonic()
    problems = done_check.run_checks(repo, [])
    assert time.monotonic() - started < 30
    assert "Timed out" in problems[0]


def test_non_ascii_repo_path_and_output(tmp_path):
    folder = tmp_path / "café"
    folder.mkdir()
    target = folder / "long.py"
    target.write_text('A = "' + "ā" * 90 + '"\n', encoding="utf-8")
    payload = {"cwd": str(folder), "tool_input": {"file_path": str(target)}}
    result = subprocess.run(
        [sys.executable, str(ROOT / "hooks" / "post_edit.py")],
        input=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        capture_output=True,
    )
    assert b"E501" in result.stderr


def test_only_a_top_level_data_folder_is_skipped(tmp_path):
    target = tmp_path / "src" / "data" / "loader.py"
    target.parent.mkdir(parents=True)
    target.write_text("A=1\n", encoding="utf-8")
    payload = {"cwd": str(tmp_path), "tool_input": {"file_path": str(target)}}
    run_hook("post_edit.py", payload)
    assert target.read_text(encoding="utf-8") == "A = 1\n"


def test_snapshot_skips_large_untracked_files(repo, monkeypatch):
    hook_io = load_hook("hook_io")
    monkeypatch.setattr(hook_io, "MAX_UNTRACKED_BYTES", 100)
    before = hook_io.snapshot_tree(repo)
    (repo / "weights [1].bin").write_bytes(b"x" * 1000)
    assert hook_io.snapshot_tree(repo) == before
    (repo / "small.txt").write_text("y\n", encoding="utf-8")
    assert hook_io.snapshot_tree(repo) != before


@pytest.mark.parametrize(
    "selected, expected", ((("PTH",), 2), (("E",), 0)), ids=("on", "off")
)
def test_pathlib_is_reported_only_where_the_repo_selects_it(
    selected, expected, tmp_path
):
    (tmp_path / "pyproject.toml").write_text(
        f"[tool.ruff.lint]\nselect = {json.dumps(list(selected))}\n",
        encoding="utf-8",
    )
    target = tmp_path / "paths.py"
    target.write_text("import os\n\nos.path.exists('a')\n", encoding="utf-8")
    payload = {"tool_input": {"file_path": str(target)}, "cwd": str(ROOT)}
    result = run_hook("post_edit.py", payload)
    assert result.returncode == expected
    assert ("PTH110" in result.stderr) == bool(expected)


def no_ruff(done_check, monkeypatch):
    monkeypatch.setattr(done_check.hook_io, "find_ruff", lambda *a, **k: None)


def test_missing_ruff_is_reported_not_blocking(repo, monkeypatch):
    done_check = load_hook("done_check")
    no_ruff(done_check, monkeypatch)
    skipped = []
    assert done_check.run_checks(repo, ["new.py"], skipped) == []
    assert "ruff not found" in skipped[0]


def test_no_ruff_note_when_no_python_file_changed(repo, monkeypatch):
    done_check = load_hook("done_check")
    no_ruff(done_check, monkeypatch)
    skipped = []
    done_check.run_checks(repo, ["notes.md"], skipped)
    assert skipped == []


def test_old_python_note_only_when_a_test_command_is_set(
    repo, tmp_path, monkeypatch
):
    done_check = load_hook("done_check")
    no_ruff(done_check, monkeypatch)
    monkeypatch.setattr(done_check, "tomllib", None)
    with_command = []
    done_check.run_checks(repo, ["notes.md"], with_command)
    assert any("3.11" in note for note in with_command)
    bare = tmp_path / "bare"
    bare.mkdir()
    without_command = []
    done_check.run_checks(bare, ["notes.md"], without_command)
    assert without_command == []


def test_command_that_cannot_start_is_reported(repo, monkeypatch):
    done_check = load_hook("done_check")

    def cannot_start(command, root):
        raise OSError("no such file")

    monkeypatch.setattr(done_check, "run_command", cannot_start)
    skipped = []
    assert done_check.run_checks(repo, ["notes.md"], skipped) == []
    assert "could not start" in skipped[0]


def test_ruff_setup_error_is_reported_not_blocking(repo, monkeypatch):
    done_check = load_hook("done_check")
    broken = [sys.executable, "-c", "import sys; sys.exit(2)"]
    monkeypatch.setattr(
        done_check.hook_io, "find_ruff", lambda *a, **k: broken
    )
    skipped = []
    assert done_check.run_checks(repo, ["new.py"], skipped) == []
    assert any("setup error" in note for note in skipped)


def test_stop_hook_passes_with_a_skip_message(repo, monkeypatch, capsys):
    done_check = load_hook("done_check")
    no_ruff(done_check, monkeypatch)
    monkeypatch.setattr(
        done_check.hook_io, "read_payload", lambda: {"cwd": str(repo)}
    )
    (repo / "new.py").write_text("A = 1\n", encoding="utf-8")
    assert done_check.main([]) == 0
    message = json.loads(capsys.readouterr().out)["systemMessage"]
    assert "Checks skipped" in message


def test_task_check_passes_with_a_skip_note_on_stderr(
    repo, monkeypatch, capsys
):
    task_check = load_hook("task_check")
    no_ruff(task_check.done_check, monkeypatch)
    monkeypatch.setattr(
        task_check.hook_io, "read_payload", lambda: {"cwd": str(repo)}
    )
    (repo / "new.py").write_text("A = 1\n", encoding="utf-8")
    assert task_check.main() == 0
    assert "Checks skipped" in capsys.readouterr().err
