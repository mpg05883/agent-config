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


@pytest.mark.parametrize(
    "command",
    (
        "rm -rf {data,checkpoints}",
        "rm -rf data/{raw,missing}",
        "rm -rf checkpoints/{model.pt,a}",
        "mv -t elsewhere data",
        "ls -d data | xargs rm -rf",
        "find data -exec rm {} \\;",
        "git mv data olddata",
        "sudo rm -rf data",
        "bash -c 'rm -rf data'",
        "rm -rf data 2>/dev/null",
    ),
)
def test_other_forms_of_deleting_data_ask(repo, command):
    assert judge(repo, command) == "ask"


@pytest.mark.parametrize(
    "command",
    (
        "Move-Item -Destination old -Path checkpoints",
        "Remove-Item -Path:data -Recurse",
        "Get-ChildItem data | Remove-Item -Recurse",
    ),
)
def test_other_powershell_deletes_ask(repo, command):
    assert judge(repo, command, "powershell") == "ask"


@pytest.mark.parametrize("target", ("/scratch/p/data", "/srv/p/checkpoints"))
def test_paths_that_start_like_a_switch_are_checked(repo, monkeypatch, target):
    monkeypatch.setattr(
        protect_paths, "is_protected", lambda path, cwd: "p" in path.parts
    )
    assert judge(repo, f"rm -rf {target}") == "ask"


@pytest.mark.parametrize(
    "command",
    (
        "cp src/x.csv data/raw/x.csv 2>&1",
        "cp src/x.csv data/raw/x.csv 2>/dev/null",
        "cp src/x.csv data/raw/",
        "cp src/x.csv data/raw",
        "mv src/x.csv data/raw/",
        "cp -r src/. data/raw",
        "cp -r raw data",
        "cp src/*.csv data/raw/",
        "cp -t data/raw src/x.csv",
        'echo "it\'s" > data/raw/x.csv',
        "echo 'a \"q' > data/raw/x.csv",
        "sed -i s/1/2/ data/raw/x.csv",
        "truncate -s 0 data/raw/x.csv",
    ),
)
def test_other_ways_of_writing_over_data_are_denied(repo, command):
    for name in ("src/x.csv", "raw/x.csv"):
        (repo / name).parent.mkdir(exist_ok=True)
        (repo / name).write_text("2\n", encoding="utf-8")
    assert judge(repo, command) == "deny"


@pytest.mark.parametrize(
    "command",
    (
        "Set-Content -Value 1 -Path data/raw/x.csv",
        "'1' | Out-File data/raw/x.csv",
        "Add-Content data/raw/x.csv 2",
        "Clear-Content data/raw/x.csv",
        "Copy-Item -Destination data/raw/x.csv -Path experiments/one/run.py",
        "Copy-Item data\\raw\\x.csv -Destination data\\raw",
    ),
)
def test_powershell_writes_over_data_are_denied(repo, command):
    assert judge(repo, command, "powershell") == "deny"


@pytest.mark.parametrize(
    "command",
    (
        "cp experiments/one/run.py data/raw/",
        "cp data/raw/x.csv copy.csv 2>&1",
        'echo "a > data/raw/x.csv"',
        "sed s/1/2/ data/raw/x.csv",
        "ls src | xargs rm",
        "bash -c 'echo hi'",
        "rm -rf build/{a,b}",
    ),
)
def test_more_ordinary_commands_run(repo, command):
    assert judge(repo, command) is None


@pytest.mark.parametrize(
    "command, verdict",
    (
        ("rm -rf data/hf", "ask"),
        ("rm -rf checkpoints/llama", "ask"),
        ("rm data/hf/t.csv", "ask"),
        ("cd data/hf && rm t.csv", "ask"),
        ("echo 2 > data/hf/t.csv", "deny"),
    ),
)
def test_nested_repos_stay_protected(repo, command, verdict):
    for name in ("data/hf", "checkpoints/llama"):
        (repo / name).mkdir(parents=True)
        (repo / name / "t.csv").write_text("1\n", encoding="utf-8")
        git(repo / name, "init", "-q")
    assert judge(repo, command) == verdict


@pytest.mark.parametrize("name", ("tree", "tree/"))
def test_removing_a_linked_worktree_by_name_is_denied(repo, linked, name):
    assert judge(repo, f"git worktree remove {name}") == "deny"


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


@pytest.fixture
def plain_tree(repo, tmp_path):
    """A linked worktree with no links, holding only tracked data files."""
    git(repo, "add", "-A")
    git(
        repo, "-c", "user.name=T", "-c", "user.email=t@e", "commit", "-qm", "a"
    )
    tree = tmp_path / "plain"
    git(repo, "worktree", "add", "-q", str(tree), "-b", "plain")
    return tree


@pytest.mark.parametrize(
    "command",
    ("rm -rf {}", "git worktree remove {}"),
)
def test_removing_a_worktree_without_links_or_new_data_runs(
    repo, plain_tree, command
):
    assert judge(repo, command.format(plain_tree.as_posix())) is None


@pytest.mark.parametrize(
    "name",
    (
        "data/raw/new.csv",
        "checkpoints/new.pt",
        "experiments/one/results/new.csv",
    ),
)
def test_removing_a_worktree_with_untracked_data_asks(repo, plain_tree, name):
    (plain_tree / name).write_text("2\n", encoding="utf-8")
    assert judge(repo, f"rm -rf {plain_tree.as_posix()}") == "ask"


def test_removing_a_worktree_with_changed_data_asks(repo, plain_tree):
    (plain_tree / "data/raw/x.csv").write_text("2\n", encoding="utf-8")
    assert judge(repo, f"rm -rf {plain_tree.as_posix()}") == "ask"


def test_deleting_data_inside_a_plain_worktree_runs(repo, plain_tree):
    """Tracked, unchanged files come back from the repo, so nothing is lost."""
    assert judge(repo, f"rm -rf {plain_tree.as_posix()}/data") is None


@pytest.mark.parametrize(
    "name",
    (
        "data/raw/new.csv",
        "checkpoints/new.pt",
        "experiments/one/results/new.csv",
    ),
)
def test_deleting_data_in_a_worktree_with_untracked_data_asks(
    repo, plain_tree, name
):
    (plain_tree / name).write_text("2\n", encoding="utf-8")
    assert judge(repo, f"rm -rf {plain_tree.as_posix()}/data") == "ask"


def test_deleting_changed_data_in_a_worktree_asks(repo, plain_tree):
    (plain_tree / "data/raw/x.csv").write_text("2\n", encoding="utf-8")
    assert judge(repo, f"rm -rf {plain_tree.as_posix()}/data") == "ask"


def test_deleting_data_in_a_worktree_with_links_asks(repo, linked):
    assert judge(repo, f"rm -rf {linked.as_posix()}/data") == "ask"


def test_the_main_checkout_with_data_still_asks(repo):
    assert judge(repo, f"rm -rf {repo.as_posix()}") == "ask"


@pytest.mark.parametrize(
    "name", ("data/new.csv", "experiments/e/results/m.csv")
)
def test_git_removing_a_worktree_with_untracked_data_asks(
    repo, plain_tree, name
):
    path = plain_tree / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("1\n", encoding="utf-8")
    command = f"git worktree remove {plain_tree.as_posix()}"
    assert judge(repo, command) == "ask"
    assert judge(repo, f"git worktree remove {plain_tree.name}") == "ask"


def test_git_removal_of_a_non_ascii_results_folder_asks(repo, plain_tree):
    path = plain_tree / "experiments/éx/results/m.csv"
    path.parent.mkdir(parents=True)
    path.write_text("1\n", encoding="utf-8")
    assert judge(repo, f"git worktree remove {plain_tree.as_posix()}") == "ask"


@pytest.mark.skipif(sys.platform != "win32", reason="Git Bash paths")
def test_git_removal_after_a_git_bash_c_option_asks(repo, plain_tree):
    (plain_tree / "data/new.csv").write_text("1\n", encoding="utf-8")
    drive, rest = repo.as_posix().split(":", 1)
    command = (
        f"git -C /{drive.lower()}{rest} worktree remove {plain_tree.name}"
    )
    assert judge(plain_tree.parent, command) == "ask"
