"""Tests for protect_paths.py, protect_runs.py and approve_prompt.py."""

import importlib.util
import json
import subprocess
import sys
import uuid
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HOOKS = ROOT / "hooks"


def load_hook(name):
    spec = importlib.util.spec_from_file_location(name, HOOKS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


approval = load_hook("approval")
protect_paths = load_hook("protect_paths")
protect_runs = load_hook("protect_runs")


def git(repo, *args):
    subprocess.run(
        ["git", "-C", str(repo), *args], check=True, capture_output=True
    )


@pytest.fixture
def repo(tmp_path):
    """A repo with data, results, a checkpoint and ordinary code."""
    path = tmp_path / "repo"
    for name in (
        "data/raw/x.csv",
        "data/.gitkeep",
        "checkpoints/model.pt",
        "experiments/one/results/acc.csv",
        "experiments/one/run.py",
        "src/pkg/data/load.py",
    ):
        (path / name).parent.mkdir(parents=True, exist_ok=True)
        (path / name).write_text("1\n", encoding="utf-8")
    git(path, "init", "-q", "-b", "main")
    return path


def judge(repo, command, dialect="posix"):
    """Return "deny", "ask" or None for a shell command run in repo."""
    call = approval.ToolCall("claude", repo, "s", command, dialect=dialect)
    verdict = protect_paths.check_command(call)
    return verdict[0] if verdict else None


@pytest.mark.parametrize(
    "command",
    (
        "rm -rf data",
        "rm data/raw/x.csv",
        "rm -r experiments/one/results",
        "rm -rf experiments/one",
        "rm -rf experiments",
        "rm -rf .",
        "mv checkpoints /tmp/elsewhere",
        "cd data && rm -rf raw",
        "rm data/raw/*.csv",
        "find data -name '*.csv' -delete",
        "git clean -fdx",
        "git rm data/raw/x.csv",
    ),
)
def test_deleting_data_or_results_asks(repo, command):
    assert judge(repo, command) == "ask"


@pytest.mark.parametrize(
    "command",
    (
        "Remove-Item -Recurse -Force data",
        "del data\\raw\\x.csv",
        "Move-Item -Path checkpoints -Destination old",
    ),
)
def test_powershell_deletes_ask(repo, command):
    assert judge(repo, command, "powershell") == "ask"


@pytest.mark.parametrize(
    "command",
    (
        "echo 2 > data/raw/x.csv",
        "cp experiments/one/run.py data/raw/x.csv",
        "mv experiments/one/run.py data/raw/x.csv",
    ),
)
def test_writing_over_data_is_denied(repo, command):
    assert judge(repo, command) == "deny"


@pytest.mark.parametrize(
    "command",
    (
        "rm experiments/one/run.py",
        "rm -rf src/pkg/data",
        "rm data/.gitkeep",
        "rm missing.txt",
        "cat data/raw/x.csv > out.txt",
        "cp data/raw/x.csv copy.csv",
        "echo 2 > data/new.csv",
        "git clean -fdxn",
        "git clean -fd",
        "git rm --cached data/raw/x.csv",
        "echo 'rm -rf data'",
        "python train.py --out results 2>&1",
    ),
)
def test_ordinary_commands_run(repo, command):
    assert judge(repo, command) is None


@pytest.mark.parametrize(
    "name, denied",
    (("data/raw/x.csv", True), ("data/new.csv", False), ("src/a.py", False)),
)
def test_editing_existing_data_is_denied(repo, name, denied):
    payload = {
        "tool_name": "Write",
        "tool_input": {"file_path": str(repo / name)},
        "cwd": str(repo),
    }
    out = run_hook("protect_paths.py", payload)
    assert ('"deny"' in out) == denied


def test_codex_patch_on_data_is_denied(repo):
    payload = {
        "tool_name": "apply_patch",
        "tool_input": {"command": "*** Update File: data/raw/x.csv"},
        "cwd": str(repo),
    }
    assert '"deny"' in run_hook("protect_paths.py", payload, "--agent=x")


@pytest.fixture
def linked(repo, tmp_path):
    """A worktree whose data folder is a link to the repo's data."""
    git(repo, "add", "src")
    git(
        repo, "-c", "user.name=T", "-c", "user.email=t@e", "commit", "-qm", "a"
    )
    tree = tmp_path / "tree"
    git(repo, "worktree", "add", "-q", str(tree), "-b", "side")
    link = tree / "data"
    if sys.platform == "win32":
        subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(link), str(repo / "data")],
            check=True,
            capture_output=True,
        )
    else:
        link.symlink_to(repo / "data", target_is_directory=True)
    yield tree
    if link.is_symlink():
        link.unlink()
    elif link.exists():
        link.rmdir()


@pytest.mark.parametrize(
    "command",
    ("git worktree remove {}", "git worktree remove --force {}", "rm -rf {}"),
)
def test_removing_a_linked_worktree_is_denied(repo, linked, command):
    assert judge(repo, command.format(linked.as_posix())) == "deny"
    assert (repo / "data" / "raw" / "x.csv").is_file()


@pytest.mark.parametrize(
    "command, asks",
    (
        ("python run.py --real", True),
        ("sbatch cli/x/run.sh --real", True),
        ("sbatch --array=0-10 run.sh", True),
        ("sbatch --array 0-99%5 run.sh", True),
        ("sbatch -a1,2,3,4,5,6,7,8,9,10,11 run.sh", True),
        ("sbatch --array=$SPEC run.sh", True),
        ("sbatch --array=0-9 run.sh", False),
        ("sbatch --array=0-20:5 run.sh", False),
        ("python run.py", False),
        ("grep -- --real run.py", False),
        ("git commit -m 'add --real flag'", False),
    ),
)
def test_expensive_runs_need_approval(command, asks):
    assert bool(protect_runs.check_segment(command)) == asks


def run_hook(script, payload, *args):
    result = subprocess.run(
        [sys.executable, str(HOOKS / script), *args],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return result.stdout


@pytest.mark.parametrize(
    "payload, decision",
    (
        (
            {
                "tool_name": "Bash",
                "tool_input": {"command": "python r.py --real"},
            },
            '"permissionDecision": "ask"',
        ),
        (
            {
                "toolCall": {
                    "name": "run_command",
                    "args": {"CommandLine": '"python r.py --real"'},
                }
            },
            '"decision": "force_ask"',
        ),
    ),
    ids=("claude", "agy"),
)
def test_each_agent_is_asked_in_its_own_format(payload, decision):
    assert decision in run_hook("protect_runs.py", payload)


def test_codex_runs_the_command_once_after_approve():
    session = f"test-{uuid.uuid4()}"
    call = {
        "session_id": session,
        "tool_name": "Bash",
        "tool_input": {"command": "python r.py --real"},
    }

    def run():
        return run_hook("protect_runs.py", call, "--agent", "codex")

    def reply(text):
        run_hook("approve_prompt.py", {"session_id": session, "prompt": text})

    try:
        assert '"deny"' in run()
        reply("no, wait")
        reply("approve")  # Nothing is waiting any more.
        assert '"deny"' in run()
        reply("approve")
        assert run() == ""
        assert '"deny"' in run()
    finally:
        approval.find_state_file(session, "runs").unlink(missing_ok=True)
