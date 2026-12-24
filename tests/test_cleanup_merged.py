"""Tests for cleanup_merged.py on real temporary repos, with a fake gh."""

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "hooks" / "cleanup_merged.py"

spec = importlib.util.spec_from_file_location("cleanup_merged", HOOK)
cleanup = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = cleanup
spec.loader.exec_module(cleanup)


def git(repo, *args):
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def commit(repo, name):
    (repo / name).write_text("1\n", encoding="utf-8")
    git(repo, "add", name)
    git(repo, "commit", "-qm", name)


def make_repo(path):
    path.mkdir()
    git(path, "init", "-q", "-b", "main")
    git(path, "config", "user.name", "Test")
    git(path, "config", "user.email", "test@example.com")
    (path / ".gitignore").write_text(
        "data/\nresults/\n.venv/\n", encoding="utf-8"
    )
    git(path, "add", ".gitignore")
    git(path, "commit", "-qm", "first")
    return path


def make_branch(repo, name):
    """Make a branch with one commit, and return to main."""
    git(repo, "switch", "-qc", name)
    commit(repo, name.replace("/", "-"))
    git(repo, "switch", "-q", "main")
    return git(repo, "rev-parse", name)


def merged_pull(branch, tip, base="main"):
    return {
        "headRefName": branch,
        "headRefOid": tip,
        "baseRefName": base,
        "state": "MERGED",
    }


def list_branches(repo):
    return set(git(repo, "branch", "--format=%(refname:short)").split())


@pytest.fixture
def repo(tmp_path):
    return make_repo(tmp_path / "project")


@pytest.fixture(autouse=True)
def pulls(monkeypatch, tmp_path):
    """The repo's pull requests, as the fake gh reports them."""
    found = []
    monkeypatch.setenv("AGENTS_CLEANUP_CONFIG", str(tmp_path / "config.json"))
    monkeypatch.setattr(cleanup, "read_pull_requests", lambda root: found)
    monkeypatch.setattr(cleanup, "is_in_use", lambda folder: None)
    monkeypatch.setattr(cleanup, "remove_via_orca", lambda root, tree: False)
    return found


def test_merged_pr_branch_is_deleted(repo, pulls):
    pulls.append(merged_pull("fix/a", make_branch(repo, "fix/a")))
    report = cleanup.clean_repo(repo, preview=False)
    assert list_branches(repo) == {"main"}
    assert report == ["deleted       fix/a   PR merged"]


def test_preview_deletes_nothing(repo, pulls):
    pulls.append(merged_pull("fix/a", make_branch(repo, "fix/a")))
    report = cleanup.clean_repo(repo, preview=True)
    assert "would delete  fix/a   PR merged" in report
    assert "fix/a" in list_branches(repo)


def test_new_commit_after_the_merge_keeps_the_branch(repo, pulls):
    pulls.append(merged_pull("fix/a", make_branch(repo, "fix/a")))
    git(repo, "switch", "-q", "fix/a")
    commit(repo, "later")
    git(repo, "switch", "-q", "main")
    cleanup.clean_repo(repo, preview=False)
    assert "fix/a" in list_branches(repo)


def test_new_empty_branch_is_kept(repo):
    git(repo, "branch", "feat/new")
    cleanup.clean_repo(repo, preview=False)
    assert "feat/new" in list_branches(repo)


def test_local_merge_commit_counts_but_fast_forward_does_not(repo):
    make_branch(repo, "feat/merged")
    git(repo, "merge", "-q", "--no-ff", "-m", "merge", "feat/merged")
    make_branch(repo, "feat/ff")
    git(repo, "merge", "-q", "--ff-only", "feat/ff")
    report = cleanup.clean_repo(repo, preview=False)
    assert list_branches(repo) == {"main", "feat/ff"}
    assert any("feat/ff" in line and "no merge" in line for line in report)


@pytest.mark.parametrize("field", ("headRefName", "baseRefName"))
def test_branch_with_an_open_pr_is_kept(repo, pulls, field):
    pulls.append(merged_pull("fix/a", make_branch(repo, "fix/a")))
    pulls.append(
        {"headRefName": "x", "baseRefName": "y", "state": "OPEN"}
        | {field: "fix/a"}
    )
    cleanup.clean_repo(repo, preview=False)
    assert "fix/a" in list_branches(repo)


def test_pr_merged_into_another_base_counts(repo, pulls):
    tip = make_branch(repo, "fix/a")
    pulls.append(merged_pull("fix/a", tip, base="feat/stack"))
    cleanup.clean_repo(repo, preview=False)
    assert "fix/a" not in list_branches(repo)


def add_worktree(repo, pulls, tmp_path):
    """Make a merged branch that is checked out in its own worktree."""
    pulls.append(merged_pull("exp/a", make_branch(repo, "exp/a")))
    tree = tmp_path / "tree"
    git(repo, "worktree", "add", "-q", str(tree), "exp/a")
    return tree


def test_clean_worktree_is_removed_and_linked_data_survives(
    repo, pulls, tmp_path
):
    tree = add_worktree(repo, pulls, tmp_path)
    (repo / "data").mkdir()
    (repo / "data" / "x.csv").write_text("1\n", encoding="utf-8")
    if sys.platform == "win32":
        subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(tree / "data"),
             str(repo / "data")],
            check=True,
            capture_output=True,
        )  # fmt: skip
    else:
        (tree / "data").symlink_to(repo / "data", target_is_directory=True)
    (tree / ".venv").mkdir()
    (tree / ".venv" / "pyvenv.cfg").write_text("x", encoding="utf-8")

    report = cleanup.clean_repo(repo, preview=False)

    assert report == ["deleted       exp/a   PR merged and its worktree"]
    assert not tree.exists()
    assert (repo / "data" / "x.csv").is_file()


@pytest.mark.parametrize("name", ("results/model.pt", "notes.txt", ".env"))
def test_worktree_with_files_at_risk_is_kept(repo, pulls, tmp_path, name):
    tree = add_worktree(repo, pulls, tmp_path)
    (tree / name).parent.mkdir(exist_ok=True)
    (tree / name).write_text("1\n", encoding="utf-8")
    report = cleanup.clean_repo(repo, preview=False)
    assert (tree / name).is_file()
    assert "exp/a" in list_branches(repo)
    assert any("but has an" in line for line in report)


@pytest.mark.skipif(sys.platform != "win32", reason="Windows only")
def test_worktree_that_holds_a_process_is_kept(repo, pulls, tmp_path):
    tree = add_worktree(repo, pulls, tmp_path)
    job = subprocess.Popen(
        [sys.executable, "-c", "print(1, flush=True); input()"],
        cwd=tree,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    )
    try:
        job.stdout.readline()
        report = cleanup.clean_repo(repo, preview=False)
        assert (tree / "exp-a").is_file()
        assert "exp/a" in list_branches(repo)
        assert any("running inside it" in line for line in report)
    finally:
        job.kill()
        job.wait()


@pytest.mark.parametrize("flag", ("--skip-worktree", "--assume-unchanged"))
def test_worktree_with_hidden_edits_is_kept(repo, pulls, tmp_path, flag):
    tree = add_worktree(repo, pulls, tmp_path)
    git(tree, "update-index", flag, "exp-a")
    (tree / "exp-a").write_text("local\n", encoding="utf-8")
    cleanup.clean_repo(repo, preview=False)
    assert (tree / "exp-a").read_text(encoding="utf-8") == "local\n"
    assert "exp/a" in list_branches(repo)


def test_current_worktree_is_kept(repo, pulls, tmp_path):
    tree = add_worktree(repo, pulls, tmp_path)
    cleanup.clean_repo(tree, preview=False)
    assert tree.is_dir()


def test_excluded_repo_is_left_alone(tmp_path, pulls):
    repo = make_repo(tmp_path / "cpsc5800project")
    pulls.append(merged_pull("fix/a", make_branch(repo, "fix/a")))
    cleanup.clean_repo(repo, preview=False)
    assert "fix/a" in list_branches(repo)


def test_first_run_keeps_what_already_exists(tmp_path, pulls):
    repo = make_repo(tmp_path / "MTBench")
    pulls.append(merged_pull("fix/old", make_branch(repo, "fix/old")))
    cleanup.clean_repo(repo, preview=True)
    pulls.append(merged_pull("fix/new", make_branch(repo, "fix/new")))
    cleanup.clean_repo(repo, preview=False)
    assert list_branches(repo) == {"main", "fix/old"}


def test_hook_does_nothing_until_enabled(repo, tmp_path):
    make_branch(repo, "feat/merged")
    git(repo, "merge", "-q", "--no-ff", "-m", "merge", "feat/merged")

    def run_hook():
        return subprocess.run(
            [sys.executable, str(HOOK)],
            input=json.dumps({"cwd": str(repo)}),
            capture_output=True,
            text=True,
            check=True,
        ).stdout

    assert run_hook() == ""
    assert "feat/merged" in list_branches(repo)
    cleanup.set_enabled(True)
    assert "deleted       feat/merged" in run_hook()
    assert "feat/merged" not in list_branches(repo)


@pytest.mark.parametrize("edited", (False, True))
def test_env_copy_blocks_removal_only_if_edited(repo, pulls, tmp_path, edited):
    (repo / ".git" / "info" / "exclude").write_text(".env\n", "utf-8")
    (repo / ".env").write_text("A=1\n", encoding="utf-8")
    pulls.append(merged_pull("fix/a", make_branch(repo, "fix/a")))
    tree = tmp_path / "tree"
    git(repo, "worktree", "add", "-q", str(tree), "fix/a")
    (tree / ".env").write_text("A=2\n" if edited else "A=1\n", "utf-8")
    cleanup.clean_repo(repo, preview=False)
    assert tree.exists() is edited
    assert (repo / ".env").read_text(encoding="utf-8") == "A=1\n"


def test_link_over_tracked_folder_does_not_block_removal(
    repo, pulls, tmp_path
):
    (repo / "kept").mkdir()
    commit(repo, "kept/.gitkeep")
    pulls.append(merged_pull("fix/a", make_branch(repo, "fix/a")))
    tree = tmp_path / "tree"
    git(repo, "worktree", "add", "-q", str(tree), "fix/a")
    (tree / "kept" / ".gitkeep").unlink()
    (tree / "kept").rmdir()
    if sys.platform == "win32":
        import _winapi

        _winapi.CreateJunction(str(repo / "kept"), str(tree / "kept"))
    else:
        (tree / "kept").symlink_to(repo / "kept", target_is_directory=True)
    cleanup.clean_repo(repo, preview=False)
    assert not tree.exists()
    assert (repo / "kept" / ".gitkeep").exists()


@pytest.mark.parametrize(
    ("reason", "removed"),
    (("linked to the main checkout", True), ("mine", False)),
)
def test_only_the_link_lock_is_released(
    repo, pulls, tmp_path, reason, removed
):
    tree = add_worktree(repo, pulls, tmp_path)
    git(repo, "worktree", "lock", "--reason", reason, str(tree))
    cleanup.clean_repo(repo, preview=False)
    assert tree.exists() is not removed


def test_orca_removal_is_preferred_when_available(
    repo, pulls, tmp_path, monkeypatch
):
    tree = add_worktree(repo, pulls, tmp_path)
    called = []

    def fake_orca(root, wt):
        called.append(wt.path.resolve())
        git(root, "worktree", "remove", str(wt.path))
        return True

    monkeypatch.setattr(cleanup, "remove_via_orca", fake_orca)

    report = cleanup.clean_repo(repo, preview=False)

    assert called == [tree.resolve()]
    assert report == ["deleted       exp/a   PR merged and its worktree"]
    assert not tree.exists()


def test_read_pull_requests_falls_back_to_rest_api(repo, monkeypatch):
    git(repo, "remote", "add", "origin", "https://github.com/o/r.git")
    monkeypatch.undo()
    monkeypatch.setenv("GH_TOKEN", "tok")

    real_run = subprocess.run

    def fake_run(cmd, *args, **kwargs):
        if cmd[0] == "gh":
            return subprocess.CompletedProcess(cmd, 1, "", "tls error")
        return real_run(cmd, *args, **kwargs)

    class FakeResp:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return json.dumps(
                [
                    {
                        "head": {"ref": "fix/a", "sha": "abc"},
                        "base": {"ref": "main"},
                        "state": "closed",
                        "merged_at": "2026-12-23T00:00:00Z",
                    }
                ]
            ).encode("utf-8")

    monkeypatch.setattr(cleanup.subprocess, "run", fake_run)
    monkeypatch.setattr(
        cleanup.urllib.request, "urlopen", lambda req, **kw: FakeResp()
    )

    pulls = cleanup.read_pull_requests(repo)

    assert pulls == [
        {
            "headRefName": "fix/a",
            "headRefOid": "abc",
            "baseRefName": "main",
            "state": "MERGED",
        }
    ]
