"""Randomized properties for the protect and cleanup hooks."""

import importlib.util
import random
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def load_hook(name):
    spec = importlib.util.spec_from_file_location(
        name, ROOT / "hooks" / f"{name}.py"
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


approval = load_hook("approval")
protect_paths = load_hook("protect_paths")
protect_runs = load_hook("protect_runs")
cleanup = load_hook("cleanup_merged")

PROTECTED = (
    "data",
    "data/raw",
    "data/raw/x.csv",
    "checkpoints",
    "checkpoints/m.pt",
    "experiments/one/results",
    "experiments/one",
    "experiments",
)


def git(repo, *args):
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


@pytest.fixture(scope="module")
def data_repo(tmp_path_factory):
    repo = tmp_path_factory.mktemp("paths") / "repo"
    for name in (
        "data/raw/x.csv",
        "checkpoints/m.pt",
        "experiments/one/results/acc.csv",
        "src/a.py",
    ):
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text("1\n", encoding="utf-8")
    git(repo, "init", "-q", "-b", "main")
    return repo


@pytest.mark.parametrize("seed", range(5))
def test_every_written_form_of_a_delete_asks(data_repo, seed):
    rng = random.Random(seed)
    for _ in range(60):
        target = rng.choice(PROTECTED)
        written = rng.choice(("{}", "./{}", "{}/", '"{}"', "'./{}'"))
        if written == "{}/" and "." in target:
            written = "{}"
        verb = rng.choice(("rm -rf", "rm -fr", "rm -r -f", "mv"))
        command = f"{verb} {written.format(target)}"
        if verb == "mv":
            command += " elsewhere"
        before = rng.choice(("", "true && ", "echo hi; ", "cd . && "))
        command = before + command
        call = approval.ToolCall(
            "claude", data_repo, "s", command, dialect="posix"
        )
        verdict = protect_paths.check_command(call)
        assert verdict and verdict[0] == "ask", command


@pytest.mark.parametrize("seed", range(5))
def test_task_count_matches_brute_force(seed):
    rng = random.Random(seed)
    for _ in range(300):
        items, total = [], 0
        for _ in range(rng.randint(1, 4)):
            first = rng.randint(0, 30)
            last = first + rng.randint(0, 30)
            step = rng.randint(1, 5)
            form = rng.randrange(3)
            if form == 0:
                items.append(f"{first}")
                total += 1
            elif form == 1:
                items.append(f"{first}-{last}")
                total += last - first + 1
            else:
                items.append(f"{first}-{last}:{step}")
                total += len([*range(first, last + 1, step)])
        spec = ",".join(items) + rng.choice(("", "%1", "%8"))
        assert protect_runs.count_tasks(spec) == total, spec


@pytest.mark.parametrize("seed", range(6))
def test_cleanup_never_loses_work(tmp_path, monkeypatch, seed):
    """Unmerged commits and files that git does not hold must survive."""
    rng = random.Random(seed)
    monkeypatch.setenv("AGENTS_CLEANUP_CONFIG", str(tmp_path / "c.json"))
    monkeypatch.setattr(cleanup, "read_pull_requests", lambda root: [])
    monkeypatch.setattr(cleanup, "is_in_use", lambda folder: None)
    repo = tmp_path / "project"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "user.name", "t")
    git(repo, "config", "user.email", "t@t")
    (repo / ".gitignore").write_text("data/\n*.log\n", encoding="utf-8")
    git(repo, "add", ".gitignore")
    git(repo, "commit", "-qm", "first")
    states = {}
    for index in range(4):
        name = f"b{index}"
        tree = tmp_path / name
        git(repo, "worktree", "add", "-q", "-b", name, str(tree))
        (tree / name).write_text("1\n", encoding="utf-8")
        git(tree, "add", name)
        git(tree, "commit", "-qm", name)
        merged = rng.random() < 0.7
        if merged:
            git(repo, "merge", "-q", "--no-ff", "-m", name, name)
        dirt = rng.choice((None, None, "edit", "new", "a b.log", "data/x"))
        if dirt == "edit":
            (tree / name).write_text("2\n", encoding="utf-8")
        elif dirt:
            (tree / dirt).parent.mkdir(parents=True, exist_ok=True)
            (tree / dirt).write_text("work\n", encoding="utf-8")
        states[name] = (tree, merged, dirt, git(repo, "rev-parse", name))

    cleanup.clean_repo(repo, preview=False)

    left = set(git(repo, "branch", "--format=%(refname:short)").split())
    for name, (tree, merged, dirt, tip) in states.items():
        removable = merged and dirt is None
        assert (name not in left) == removable, (name, merged, dirt)
        assert tree.exists() != removable, (name, merged, dirt)
        if dirt and dirt != "edit":
            assert (tree / dirt).read_text(encoding="utf-8") == "work\n"
        if not merged:
            assert git(repo, "rev-parse", name) == tip
