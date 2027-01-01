"""Exercise hooks in a disposable worktree with a local check-only launcher."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hooks"))
import experiment_gate as gate  # noqa: E402

NAME = "2026-12-25_sample"
RESULTS = Path("experiments") / NAME / "results"
REGISTRY = RESULTS / "reviews/exp%2Fsample"


def write(path, time, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = data if isinstance(data, str) else json.dumps(data)
    path.write_text(text, encoding="utf-8")
    os.utime(path, (time, time))


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.delenv("EXPERIMENT_REVIEW_CHILD", raising=False)
    subprocess.run(
        ["git", "init", "-q", "-b", "exp/sample", str(tmp_path)], check=True
    )
    write(
        tmp_path / REGISTRY / "registration.json",
        100,
        {"branch": "exp/sample", "experiment": NAME, "implementer": "codex"},
    )
    launcher = tmp_path / "review.py"
    launcher.write_text(
        "import sys, pathlib\n"
        "assert pathlib.Path.cwd() == pathlib.Path(__file__).parent\n"
        f"assert sys.argv[1:4] == ['check', '{NAME}', '--stage']\n"
        "sys.exit(sys.argv[4])\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(gate, "LAUNCHER", launcher)
    return tmp_path


@pytest.mark.parametrize("manifest", ["run.json", "full/model/run.json"])
def test_remind_only_for_new_results_without_post_run_attempt(repo, manifest):
    marker = repo / RESULTS / manifest
    write(marker, 90, {})
    write(repo / RESULTS / "dev/run.json", 125, {})
    assert gate.stop_reason(repo) is None
    write(marker, 150, {})
    write(repo / REGISTRY / "one/attempt.json", 200, {"stage": "pre-run"})
    assert f"post-run {NAME}" in gate.stop_reason(repo)
    write(
        repo / REGISTRY / "two/attempt.json",
        250,
        {"stage": "post-run", "status": "failed"},
    )
    assert gate.stop_reason(repo) is None
    write(marker, 300, {})
    assert gate.stop_reason(repo)


def test_status_is_scoped_to_experiment_and_column(repo):
    index = repo / "experiments/README.md"
    row = f"| date | `{NAME}` | Completed | text |"
    write(index, 80, row)
    assert gate.stop_reason(repo) is None
    write(index, 150, row.replace(NAME, NAME + "_other"))
    assert gate.stop_reason(repo) is None
    write(index, 200, row.replace("Completed", "In progress | Completed"))
    assert gate.stop_reason(repo) is None
    write(index, 300, row)
    assert gate.stop_reason(repo)


@pytest.mark.parametrize("skip", ["child", "other branch", "unregistered"])
def test_unrelated_context_is_ignored(repo, skip, monkeypatch):
    write(repo / RESULTS / "run.json", 150, {})
    if skip == "child":
        monkeypatch.setenv("EXPERIMENT_REVIEW_CHILD", "1")
    elif skip == "other branch":
        subprocess.run(["git", "switch", "-c", "other"], cwd=repo, check=True)
    else:
        (repo / REGISTRY).rename(repo / "archived")
    assert gate.stop_reason(repo) is None
    assert gate.pr_reason(repo) is None
    assert gate.launch_reason(repo, f"sbatch cli/{NAME}/run.sh") is None


@pytest.mark.parametrize(
    "command",
    [
        f"uv run python experiments/{NAME}/run.py --real",
        f'sbatch --array=1-4 "cli/{NAME}/run.sh"',
        rf"python .\experiments\{NAME}\run.py --real",
        f"echo --dev && sbatch cli/{NAME}/run.sh --real",
    ],
)
def test_launch_checks_pre_run(repo, command):
    assert gate.launch_reason(repo, command) == "pre-run"


@pytest.mark.parametrize(
    "command",
    [
        f"python experiments/{NAME}/run.py --dev",
        f"sbatch cli/{NAME}/run.sh --dev",
        f"sbatch --job-name=sample cli/{NAME}/run.sh",
        f"sbatch cli/{NAME}/run.sh --render-only",
        f"sbatch cli/{NAME}/download_wandb.sh",
        f"sbatch cli/{NAME}_other/run.sh",
        f'echo "sbatch cli/{NAME}/run.sh"',
        f"cat experiments/{NAME}/run.py && python other.py --real",
    ],
)
def test_skip_non_launches(repo, command):
    assert gate.launch_reason(repo, command) is None


def test_pr_requires_successful_post_run_check(repo):
    assert gate.pr_reason(repo) == "post-run"
    gate.LAUNCHER.write_text("raise SystemExit(0)", encoding="utf-8")
    assert gate.pr_reason(repo) is None
    assert gate.launch_reason(repo, f"sbatch cli/{NAME}/run.sh") is None


def test_timeout_blocks_pr(repo, monkeypatch):
    run = subprocess.run

    def timeout(args, **kwargs):
        if args[0] == sys.executable:
            assert kwargs["timeout"] == 6
            raise subprocess.TimeoutExpired(args, 6)
        return run(args, **kwargs)

    monkeypatch.setattr(subprocess, "run", timeout)
    assert "Could not verify" in gate.pr_reason(repo)


def test_completed_dev_run_prompts_pre_run_only(repo):
    write(repo / RESULTS / "dev/trial/run.json", 120, {"dev": True})
    assert f"pre-run {NAME}" in gate.stop_reason(repo)
    write(repo / REGISTRY / "one/attempt.json", 140, {"stage": "pre-run"})
    assert gate.stop_reason(repo) is None


def test_stop_prompt_asks_for_the_loop_and_not_a_second_review(repo):
    write(repo / RESULTS / "dev/trial/run.json", 120, {"dev": True})
    reason = gate.stop_reason(repo)
    assert "review loop" in reason
    assert "already running" in reason


def test_unreadable_records_block_launch_and_pr(repo, monkeypatch):
    def fail(*_):
        raise PermissionError("locked record")

    monkeypatch.setattr(gate.records, "adopt_worktree_records", fail)
    assert "locked record" in gate.pr_reason(repo)
    launch = f"sbatch cli/{NAME}/run.sh --real"
    assert "locked record" in gate.launch_reason(repo, launch)
    assert gate.stop_reason(repo) is None
