"""Randomized checks of the files and tests the git hooks pick."""

import importlib.util
import random
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/check_changed.py"
spec = importlib.util.spec_from_file_location("check_changed", SCRIPT)
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)


def make_repo(root):
    def git(*args):
        done = subprocess.run(
            ["git", *args],
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
        )
        return done.stdout.strip()

    git("init", "-q", "-b", "main")
    git("config", "user.email", "test@example.org")
    git("config", "user.name", "Test")
    git("config", "commit.gpgsign", "false")
    return git


@pytest.mark.parametrize("seed", range(20))
def test_selection_follows_any_import_graph(tmp_path, seed):
    rng = random.Random(seed)
    git = make_repo(tmp_path)
    names = [f"mod{i}" for i in range(6)]
    graph = {
        n: {m for m in names if m != n and rng.random() < 0.2} for n in names
    }
    for folder in ("lib", "tests"):
        (tmp_path / folder).mkdir()
    for name, deps in graph.items():
        lines = [
            rng.choice(
                ["import {}", "from {} import x", "import os, {}"]
            ).format(dep)
            for dep in sorted(deps)
        ]
        (tmp_path / f"lib/{name}.py").write_text("\n".join(lines))
        (tmp_path / f"tests/test_{name}.py").write_text(f"import {name}\n")
    git("add", "-A")
    changed = set(rng.sample(names, rng.randint(1, 2)))
    affected = set(changed)
    while True:
        more = {n for n in names if graph[n] & affected} - affected
        if not more:
            break
        affected |= more
    picked = checks.select_tests({f"lib/{n}.py" for n in changed}, tmp_path)
    assert picked == sorted(f"tests/test_{n}.py" for n in affected)


@pytest.mark.parametrize("seed", range(10))
def test_push_lists_every_file_that_differs(tmp_path, seed):
    rng = random.Random(seed)
    git = make_repo(tmp_path)
    names = [f"f{i}.txt" for i in range(6)] + ["sp ace.txt", "é.txt"]
    (tmp_path / "base.txt").write_text("base")
    snapshots = [{"base.txt": "base"}]
    shas = []

    def commit():
        git("add", "-A")
        git("commit", "-qm", "c", "--allow-empty")
        shas.append(git("rev-parse", "HEAD"))

    commit()
    for step in range(5):
        files = dict(snapshots[-1])
        for name in rng.sample(names, rng.randint(1, 3)):
            if name in files and rng.random() < 0.4:
                del files[name]
                (tmp_path / name).unlink()
            else:
                files[name] = f"{step}-{rng.random()}"
                (tmp_path / name).write_text(files[name])
        snapshots.append(files)
        commit()
    old, new = sorted(rng.sample(range(len(shas)), 2))
    before, after = snapshots[old], snapshots[new]
    expected = {n for n in {*before, *after} if before.get(n) != after.get(n)}
    line = f"refs/heads/main {shas[new]} refs/heads/main {shas[old]}"
    assert checks.list_pushed([line], tmp_path) == expected
    git("update-ref", "refs/remotes/origin/main", shas[old])
    unknown = "1" * 40
    for remote in (checks.ZERO, unknown):
        line = f"refs/heads/b {shas[new]} refs/heads/b {remote}"
        assert checks.list_pushed([line], tmp_path) == expected
