"""Exercise the review CLI in isolated Git repos without a live reviewer."""

import importlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = (
    Path(__file__).resolve().parents[1] / "skills/review-experiment/scripts"
)
NAME = "2026-12-25_sample"
PLAN = Path("notes/writeups") / f"{NAME}.md"
RUN = Path("experiments") / NAME / "results/full/trial"
RECORDS = RUN.parents[1] / "reviews/exp%2Fsample"
REPORT = """## 1. Executive verdict
The sample's fixed seed makes its planned baseline reproducible.
## 2. Findings by severity
### Critical
None
### High
None
### Medium
None
### Low
None
## 3. Experiment plan coverage
The baseline uses seed 42 as specified in approved-plan.md.
## 4. Cross-experiment findings
The scope covers seed consistency only. No ranking is claimed.
## 5. Verification performed
I compared the seed in source/run.py with the registered plan.
## 6. Recommended next steps
Record the seed with each baseline score before publishing.
Verdict: READY
"""


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf8")


def init_repo(root):
    def git(*args):
        subprocess.run(["git", *args], cwd=root, check=True)

    root.mkdir()
    git("init", "-q", "-b", "main")
    git("config", "user.email", "test@example.org")
    git("config", "user.name", "Test")
    git("config", "commit.gpgsign", "false")
    write(root / PLAN, "Use seed 42.")
    write(root / "run.py", "seed = 42")
    git("add", "-f", str(PLAN), "run.py")
    git("commit", "-qm", "baseline")
    git("switch", "-qc", "exp/sample")


@pytest.fixture
def review(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    monkeypatch.delenv("EXPERIMENT_REVIEW_CHILD", raising=False)
    module = importlib.import_module("review")
    monkeypatch.setattr(module, "_invoke", lambda *_: (REPORT, "fake"))
    root = tmp_path / "primary"
    init_repo(root)
    monkeypatch.chdir(root)
    return module


@pytest.mark.parametrize(
    ("implementer", "expected"),
    [
        ("codex", "antigravity"),
        ("claude-code", "antigravity"),
        ("antigravity", "claude-code"),
    ],
)
def test_only_the_independent_route_is_tried(
    review, monkeypatch, implementer, expected
):
    calls = []

    def unavailable(reviewer, *_):
        calls.append(reviewer)
        raise ValueError("CLI offline")

    monkeypatch.setattr(review, "_invoke", unavailable)
    assert review.main(["register", NAME, "--by", implementer]) == 0
    assert review.main(["pre-run", NAME]) == 1
    assert calls == [expected]
    assert review.main(["check", NAME, "--stage", "pre-run"]) == 1


def test_isolated_copy_preserves_approved_plan_and_checkout(
    review, monkeypatch
):
    register = ["register", NAME, "--by", "codex"]
    assert review.main(register) == 0
    write(PLAN, "Use seed 43.")
    assert review.main(register) == 1
    write(Path("helper.py"), "seed = 43")
    write(RUN / "run.json", "{}")
    for path in (
        Path(".env.local"),
        Path("notes/meetings/synthetic.md"),
        RUN / "credentials.json",
        RUN / "checkpoints/model.bin",
    ):
        write(path, "private-canary")
    subprocess.run(
        ["git", "add", "-f", ".env.local", "notes/meetings/synthetic.md"],
        check=True,
    )
    root = Path.cwd()
    index = Path(".git/index").read_bytes()

    def inspect(reviewer, workspace, *_):
        assert not workspace.is_relative_to(root)
        target = workspace / "target-1"
        assert (target / "approved-plan.md").read_bytes() == b"Use seed 42."
        assert (target / "source" / PLAN).read_bytes() == b"Use seed 43."
        assert b"+Use seed 43." in (target / "changes.diff").read_bytes()
        assert (target / "outputs/run.json").is_file()
        for file in target.rglob("*"):
            if file.is_file():
                assert b"private-canary" not in file.read_bytes()
        helper = target / "source/helper.py"
        assert helper.read_bytes() == b"seed = 43"
        write(helper, "changed in copy")
        return REPORT, "fake"

    monkeypatch.setattr(review, "_invoke", inspect)
    assert review.main(["post-run", NAME]) == 0
    assert Path("helper.py").read_bytes() == b"seed = 43"
    assert PLAN.read_bytes() == b"Use seed 43."
    assert Path(".git/index").read_bytes() == index


@pytest.mark.parametrize(
    "changed", [Path("run.py"), Path("untracked.py"), RUN / "scores.csv"]
)
def test_changed_evidence_invalidates_post_run(review, changed, capsys):
    assert review.main(["register", NAME, "--by", "codex"]) == 0
    write(RUN / "run.json", "{}")
    write(RUN / "scores.csv", "accuracy\n0.8")
    check = ["check", NAME, "--stage", "post-run"]
    assert review.main(["post-run", NAME]) == 0
    assert review.main(check) == 0
    write(changed, "edited")
    assert review.main(check) == 1
    assert "Stale" in capsys.readouterr().err


def test_compare_cannot_replace_individual_review(
    review, monkeypatch, tmp_path
):
    peer = tmp_path / "peer"
    init_repo(peer)
    register = ["register", NAME, "--by", "codex"]
    with monkeypatch.context() as context:
        context.chdir(peer)
        assert review.main(register) == 0
        write(Path("peer.py"), "seed = 42")
    assert review.main(register) == 0

    def compare(reviewer, workspace, *_):
        assert (workspace / "target-2/source/peer.py").is_file()
        assert not (workspace / "target-1/source/peer.py").exists()
        return REPORT, "fake"

    monkeypatch.setattr(review, "_invoke", compare)
    args = ["compare", NAME, "--stage", "pre-run", "--peer", str(peer), NAME]
    assert review.main(args) == 0
    assert review.main(["check", NAME, "--stage", "pre-run"]) == 1


def test_recheck_uses_prior_report_and_rejects_partial_answer(
    review, monkeypatch
):
    assert review.main(["register", NAME, "--by", "codex"]) == 0
    check = ["check", NAME, "--stage", "pre-run"]
    assert review.main(["pre-run", NAME]) == 0
    assert review.main(check) == 0

    def incomplete(reviewer, workspace, *_):
        assert (workspace / "previous.md").read_text(encoding="utf8") == REPORT
        return "Verdict: READY", "fake"

    monkeypatch.setattr(review, "_invoke", incomplete)
    assert review.main(["recheck", NAME, "--stage", "pre-run"]) == 1
    assert review.main(check) == 1


@pytest.mark.parametrize("tier", ["Critical", "High"])
def test_severe_findings_override_ready_verdict(review, tier):
    report = REPORT.replace(
        f"### {tier}\nNone",
        f"### {tier}\n- [{tier} 1] Held-out labels leaked into training.",
    )
    assert review._validate(report)[0] == "BLOCKED"


def test_waiver_cannot_follow_reused_number(review, monkeypatch):
    high = REPORT.replace(
        "### High\nNone", "### High\n- [High 1] Coverage gap"
    )
    assert review.main(["register", NAME, "--by", "codex"]) == 0
    monkeypatch.setattr(review, "_invoke", lambda *_: (high, "fake"))
    assert review.main(["pre-run", NAME]) == 2
    args = [
        "recheck",
        NAME,
        "--stage",
        "pre-run",
        "--accept-high",
        "High 1",
        "--reason",
        "Approved coverage exception",
    ]
    assert review.main(args) == 0
    assert review.main(["check", NAME, "--stage", "pre-run"]) == 0
    high = high.replace("Coverage gap", "Coverage gap\n  Additional sites")
    assert review.main(args) == 2
    high = high.replace("Coverage gap", "Test leakage")
    assert review.main(args) == 2


def test_changed_high_cannot_inherit_waiver_on_next_recheck(
    review, monkeypatch
):
    high = REPORT.replace(
        "### High\nNone", "### High\n- [High 1] Coverage gap"
    )
    assert review.main(["register", NAME, "--by", "codex"]) == 0
    monkeypatch.setattr(review, "_invoke", lambda *_: (high, "fake"))
    assert review.main(["pre-run", NAME]) == 2
    args = ["recheck", NAME, "--stage", "pre-run"]
    args += ["--accept-high", "High 1", "--reason", "Coverage exception"]
    assert review.main(args) == 0
    receipts = RECORDS
    latest = review._latest(receipts, "pre-run")
    assert review._read(latest / "receipt.json")["changed_waivers"] == []
    assert review._read(latest / "receipt.json")["plan"] == PLAN.as_posix()
    high = high.replace("Coverage gap", "Test leakage")
    # The second recheck must not bind the waiver to the changed text.
    for _ in range(2):
        assert review.main(args) == 2
        latest = review._latest(receipts, "pre-run")
        receipt = review._read(latest / "receipt.json")
        assert receipt["changed_waivers"] == ["High 1"]
    # A new reason is a new user decision about the latest report.
    args[-1] = "Leakage accepted too"
    assert review.main(args) == 0


def test_altered_receipt_cannot_clear_block(review, monkeypatch):
    assert review.main(["register", NAME, "--by", "codex"]) == 0
    bad = REPORT.replace("READY", "BLOCKED")
    monkeypatch.setattr(review, "_invoke", lambda *_: (bad, "fake"))
    assert review.main(["pre-run", NAME]) == 2
    receipt = next(RECORDS.rglob("receipt.json"))
    review._save(receipt, dict(review._read(receipt), verdict="READY"))
    assert review.main(["check", NAME, "--stage", "pre-run"]) == 1


@pytest.mark.parametrize("folder", ["dev", "figures", "wandb"])
def test_related_outputs_and_history(review, monkeypatch, folder):
    stage = "pre-run" if folder == "dev" else "post-run"
    path = RUN.parents[1] / folder / "metrics.csv"
    write(path, "score\n2\n6\n")
    assert review.main(["register", NAME, "--by", "codex"]) == 0
    sha = review.git(Path.cwd(), "rev-parse", "HEAD")
    write(RUN / "run.json", '{"git_commit":"' + sha + '"}')
    write(Path("run.py"), "seed = 43")

    def inspect(reviewer, workspace, *_):
        target = workspace / "target-1"
        related = Path("related-results") / folder
        assert (target / related / "metrics.csv").exists()
        stats = review._read(target / "checks" / related / "metrics.csv.json")
        assert stats["columns"]["score"]["sum"] == 8
        if stage == "post-run":
            assert "-seed = 42" in (target / "since-launch.diff").read_text()
        return REPORT, "fake"

    monkeypatch.setattr(review, "_invoke", inspect)
    assert review.main([stage, NAME]) == 0
    assert review.main(["check", NAME, "--stage", stage]) == 0
    write(path, "score\n7\n")
    assert review.main(["check", NAME, "--stage", stage]) == 1


def test_retained_finding_may_keep_its_number(review):
    report = REPORT.replace("### High\nNone", "### High\n- [High 3] Kept.")
    findings = review._validate(report)[1]
    assert findings["High"] == ["High 3"]
    accepted = {"High 3": "Kept."}
    assert review._validate(report, accepted)[0] != "BLOCKED"


@pytest.mark.parametrize(
    "bullets",
    ["- [High 1] a\n- [High 1] b", "- [Medium 1] wrong tier"],
)
def test_duplicate_or_misplaced_ids_are_rejected(review, bullets):
    report = REPORT.replace("### High\nNone", f"### High\n{bullets}")
    with pytest.raises(ValueError, match="Malformed findings"):
        review._validate(report)


@pytest.mark.parametrize(
    ("payload", "expected"),
    [
        ({"subtype": "success", "result": "report"}, "report"),
        ({"subtype": "success", "result": "report", "is_error": True}, None),
        ({"subtype": "error_max_turns"}, None),
    ],
)
def test_claude_reviewer_accepts_only_completed_responses(
    tmp_path, monkeypatch, payload, expected
):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    module = importlib.import_module("review")
    done = subprocess.CompletedProcess([], 0, json.dumps(payload), "")
    monkeypatch.setattr(module.shutil, "which", lambda name: name)
    monkeypatch.setattr(module.subprocess, "run", lambda *_, **__: done)
    if expected:
        answer = module._invoke("claude-code", tmp_path, None, 1)[0]
        assert answer == expected
    else:
        with pytest.raises(ValueError, match="no completed response"):
            module._invoke("claude-code", tmp_path, None, 1)


def test_claude_reviewer_runs_read_only_and_isolated(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    module = importlib.import_module("review")
    seen = {}

    def run(cmd, **options):
        seen.update(cmd=cmd, **options)
        payload = {"subtype": "success", "result": "report"}
        return subprocess.CompletedProcess(cmd, 0, json.dumps(payload), "")

    monkeypatch.setattr(module.shutil, "which", lambda name: name)
    monkeypatch.setattr(module.subprocess, "run", run)
    module._invoke("claude-code", tmp_path, None, 1)
    cmd = seen["cmd"]
    assert {
        "--print",
        "--safe-mode",
        "--restricted",
        "--strict-mcp-config",
        "--no-session-persistence",
    } <= set(cmd)
    assert cmd[cmd.index("--tools") + 1] == "Read,Glob,Grep"
    assert cmd[cmd.index("--permission-mode") + 1] == "dontAsk"
    assert seen["cwd"] == tmp_path
    assert seen["env"]["EXPERIMENT_REVIEW_CHILD"] == "1"
    assert "REVIEW.md" in seen["input"]


def test_history_counts_reviews_since_the_last_clean_one(
    review, monkeypatch, capsys
):
    def history():
        capsys.readouterr()
        assert review.main(["history", NAME, "--stage", "pre-run"]) == 0
        return json.loads(capsys.readouterr().out)

    assert review.main(["register", NAME, "--by", "codex"]) == 0
    assert history()["reviews"] == 0
    held = REPORT.replace("### High\nNone", "### High\n- [High 1] x")
    assert held != REPORT
    monkeypatch.setattr(review, "_invoke", lambda *_: (held, "fake"))
    review.main(["pre-run", NAME])
    review.main(["recheck", NAME, "--stage", "pre-run"])
    assert history()["reviews"] == 2
    assert history()["report"].endswith("review.md")
    monkeypatch.setattr(review, "_invoke", lambda *_: (REPORT, "fake"))
    review.main(["recheck", NAME, "--stage", "pre-run"])
    assert history()["reviews"] == 0
    assert history()["has_report"]


def test_recheck_moves_to_a_newer_run_than_the_pinned_one(review, capsys):
    def recheck():
        capsys.readouterr()
        assert review.main(["recheck", NAME, "--stage", "post-run"]) == 0
        path = Path(capsys.readouterr().out.split("READY ")[1].strip())
        receipt = json.loads((path.parent / "receipt.json").read_bytes())
        return receipt["results"], receipt["auto_results"]

    assert review.main(["register", NAME, "--by", "codex"]) == 0
    write(RUN / "run.json", "{}")
    pinned = ["post-run", NAME, "--results", "full/trial"]
    assert review.main(pinned) == 0
    newer = RUN.parent / "newer"
    write(newer / "run.json", "{}")
    later = (RUN / "run.json").stat().st_mtime_ns + 10**9
    os.utime(newer / "run.json", ns=(later, later))
    assert recheck() == ("full/newer", True)


def test_recheck_keeps_outputs_that_have_no_run_manifest(review, capsys):
    assert review.main(["register", NAME, "--by", "codex"]) == 0
    write(RUN / "scores.csv", "accuracy\n0.8")
    pinned = ["post-run", NAME, "--results", "full/trial"]
    assert review.main(pinned) == 0
    assert review.main(["recheck", NAME, "--stage", "post-run"]) == 0
    assert review.main(["check", NAME, "--stage", "post-run"]) == 0


def test_history_reset_lasts_beyond_one_call(review, monkeypatch, capsys):
    def reviews(*flags):
        capsys.readouterr()
        argv = ["history", NAME, "--stage", "pre-run", *flags]
        assert review.main(argv) == 0
        return json.loads(capsys.readouterr().out)["reviews"]

    held = REPORT.replace("### High\nNone", "### High\n- [High 1] x")
    monkeypatch.setattr(review, "_invoke", lambda *_: (held, "fake"))
    assert review.main(["register", NAME, "--by", "codex"]) == 0
    review.main(["pre-run", NAME])
    review.main(["recheck", NAME, "--stage", "pre-run"])
    assert reviews("--reset") == 0
    review.main(["recheck", NAME, "--stage", "pre-run"])
    assert reviews() == 1


@pytest.mark.parametrize("copied_time", [False, True])
def test_recheck_keeps_a_chosen_export_over_an_older_run(
    review, capsys, copied_time
):
    assert review.main(["register", NAME, "--by", "codex"]) == 0
    write(RUN / "run.json", "{}")
    export = RUN.parent / "export"
    write(export / "scores.csv", "accuracy\n0.8")
    if copied_time:
        write(export / "run.json", "{}")
        stamp = (RUN / "run.json").stat().st_mtime_ns
        os.utime(export / "run.json", ns=(stamp, stamp))
    pinned = ["post-run", NAME, "--results", "full/export"]
    assert review.main(pinned) == 0
    capsys.readouterr()
    assert review.main(["recheck", NAME, "--stage", "post-run"]) == 0
    path = Path(capsys.readouterr().out.split("READY ")[1].strip())
    receipt = json.loads((path.parent / "receipt.json").read_bytes())
    assert receipt["results"] == "full/export"


def test_check_flags_a_newer_run_after_a_bare_recheck(review, capsys):
    assert review.main(["register", NAME, "--by", "codex"]) == 0
    write(RUN / "run.json", "{}")
    pinned = ["post-run", NAME, "--results", "full/trial"]
    assert review.main(pinned) == 0
    assert review.main(["recheck", NAME, "--stage", "post-run"]) == 0
    newer = RUN.parent / "newer"
    write(newer / "run.json", "{}")
    later = (RUN / "run.json").stat().st_mtime_ns + 10**9
    os.utime(newer / "run.json", ns=(later, later))
    assert review.main(["check", NAME, "--stage", "post-run"]) == 1
    assert "A different run is current" in capsys.readouterr().err


def test_validate_allows_subheadings_outside_section_two(review):
    with_sub = REPORT.replace(
        "## 5. Verification performed\n",
        "## 5. Verification performed\n### Executed checks\n### High\n",
    )
    verdict, findings = review._validate(with_sub)
    assert verdict == "READY"
    assert findings == {"Critical": [], "High": [], "Medium": [], "Low": []}

    bad_sec2 = REPORT.replace(
        "### Low\nNone\n", "### Low\nNone\n### Extra\nNone\n"
    )
    with pytest.raises(ValueError, match="Incomplete or malformed report"):
        review._validate(bad_sec2)


def git(*args, cwd=None):
    subprocess.run(["git", *args], cwd=cwd, check=True)


def link_folder(link, target):
    target.mkdir(parents=True, exist_ok=True)
    link.parent.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        importlib.import_module("_winapi").CreateJunction(
            str(target), str(link)
        )
    else:
        link.symlink_to(target, target_is_directory=True)


@pytest.mark.parametrize("linked", [True, False])
def test_reviews_survive_removing_the_worktree(
    review, monkeypatch, tmp_path, linked
):
    main = Path.cwd()
    write(main / ".git/info/exclude", "experiments/**/results\n")
    tree = tmp_path / "tree"
    git("worktree", "add", "-qb", "exp/tree", str(tree))
    results = Path("experiments") / NAME / "results"
    if linked:
        link_folder(tree / results, main / results)
    monkeypatch.chdir(tree)
    assert review.main(["register", NAME, "--by", "codex"]) == 0
    assert review.main(["pre-run", NAME]) == 0
    monkeypatch.chdir(main)
    if linked:
        # Remove the link itself first, never what it points to.
        link = tree / results
        link.rmdir() if os.name == "nt" else link.unlink()
    git("worktree", "remove", str(tree))
    kept = main / results / "reviews/exp%2Ftree"
    assert list(kept.glob("*/receipt.json"))


def test_flat_results_ignore_the_saved_reports(review):
    flat = RUN.parents[1]
    write(flat / "scores.csv", "accuracy\n0.8")
    assert review.main(["register", NAME, "--by", "codex"]) == 0
    assert review.main(["post-run", NAME, "--results", "."]) == 0
    assert review.main(["check", NAME, "--stage", "post-run"]) == 0
    status = subprocess.check_output(
        ["git", "status", "--porcelain", "-uall"], text=True
    )
    assert "results/reviews" not in status
    records = ["post-run", NAME, "--results", "reviews"]
    assert review.main(records) == 1


def test_branches_with_one_experiment_name_stay_apart(review):
    assert review.main(["register", NAME, "--by", "codex"]) == 0
    assert review.main(["pre-run", NAME]) == 0
    git("switch", "-qc", "exp/other")
    check = ["check", NAME, "--stage", "pre-run"]
    assert review.main(check) == 1
    assert review.main(["register", NAME, "--by", "antigravity"]) == 0


@pytest.mark.parametrize("command", [["migrate"], []])
def test_old_records_still_clear_the_check(review, command):
    assert review.main(["register", NAME, "--by", "codex"]) == 0
    assert review.main(["pre-run", NAME]) == 0
    old = Path(".git/experiment-reviews") / NAME
    old.parent.mkdir()
    RECORDS.rename(old)
    if command:
        assert review.main(command) == 0
        assert list(RECORDS.glob("*/receipt.json"))
    assert review.main(["check", NAME, "--stage", "pre-run"]) == 0
    assert list(old.glob("*/receipt.json"))


def test_path_prints_the_record_folder(review, capsys):
    assert review.main(["path", NAME]) == 0
    assert capsys.readouterr().out.strip() == RECORDS.resolve().as_posix()


def test_interrupted_copy_is_repaired(review, monkeypatch):
    assert review.main(["register", NAME, "--by", "codex"]) == 0
    old = Path(".git/experiment-reviews") / NAME
    old.parent.mkdir()
    RECORDS.rename(old)
    records = importlib.import_module("records")

    def die(source, target):
        Path(target).write_text("{", encoding="utf8")
        raise OSError("disk full")

    with monkeypatch.context() as context:
        context.setattr(records.shutil, "copy2", die)
        assert review.main(["migrate"]) == 1
    assert review.main(["migrate"]) == 0
    copied = RECORDS / "registration.json"
    assert copied.read_bytes() == (old / "registration.json").read_bytes()


def quota_full(*names):
    """Fake reviewers of which the named ones have no usage left."""

    def invoke(reviewer, workspace, model, timeout):
        calls.append((reviewer, model))
        if reviewer in names:
            raise sys.modules["review"].QuotaError("Quota is full.")
        return REPORT, "fake"

    calls = []
    return invoke, calls


@pytest.mark.parametrize(
    ("implementer", "full", "used"),
    [
        ("claude-code", ["antigravity"], "codex"),
        ("claude-code", ["antigravity", "codex"], "claude-code"),
        ("codex", ["antigravity"], "claude-code"),
        ("antigravity", ["claude-code", "codex"], "antigravity"),
    ],
)
def test_full_quota_falls_back_in_order(
    review, monkeypatch, implementer, full, used
):
    invoke, calls = quota_full(*full)
    monkeypatch.setattr(review, "_invoke", invoke)
    assert review.main(["register", NAME, "--by", implementer]) == 0
    assert review.main(["pre-run", NAME, "--model", "first-model"]) == 0
    assert calls[0] == (full[0], "first-model")
    assert calls[-1] == (used, None)
    assert review.main(["check", NAME, "--stage", "pre-run"]) == 0
    receipt = next(RECORDS.rglob("receipt.json"))
    data = review._read(receipt)
    assert (data["reviewer"], data["skipped"]) == (used, full)
    # A fallback receipt is only valid with the skips that justify it.
    review._save(receipt, dict(data, skipped=[]))
    review._save(
        receipt.parent / "attempt.json",
        dict(review._read(receipt.parent / "attempt.json"), skipped=[]),
    )
    assert review.main(["check", NAME, "--stage", "pre-run"]) == 1


def test_every_quota_full_gives_no_clearance(review, monkeypatch):
    invoke, calls = quota_full("antigravity", "codex", "claude-code")
    monkeypatch.setattr(review, "_invoke", invoke)
    assert review.main(["register", NAME, "--by", "codex"]) == 0
    assert review.main(["pre-run", NAME]) == 1
    assert len(calls) == 3
    assert not list(RECORDS.rglob("receipt.json"))


@pytest.mark.parametrize(
    ("reviewer", "stdout", "stderr", "full"),
    [
        ("claude-code", "You've hit your session limit", "", True),
        ("antigravity", "", "RESOURCE_EXHAUSTED: Individual quota", True),
        ("codex", "", "You've hit your usage limit. Upgrade", True),
        ("codex", "", "sandbox setup failed", False),
        ("claude-code", "not logged in", "", False),
    ],
)
def test_only_quota_errors_allow_fallback(
    tmp_path, monkeypatch, reviewer, stdout, stderr, full
):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    module = importlib.import_module("review")
    done = subprocess.CompletedProcess([], 1, stdout, stderr)
    monkeypatch.setattr(module.shutil, "which", lambda name: name)
    monkeypatch.setattr(module.subprocess, "run", lambda *_, **__: done)
    with pytest.raises(ValueError) as caught:
        module._invoke(reviewer, tmp_path, None, 1)
    assert isinstance(caught.value, module.QuotaError) is full


def failed_events(message):
    return "\n".join(
        json.dumps(event)
        for event in (
            {"type": "turn.started"},
            {"type": "error", "message": message},
            {"type": "turn.failed", "error": {"message": message}},
        )
    )


QUOTED = json.dumps(
    {"type": "item.completed", "item": {"text": "retries insufficient_quota"}}
)


@pytest.mark.parametrize(
    ("reviewer", "code", "stdout", "stderr", "full"),
    [
        (
            "codex",
            1,
            failed_events("Quota exceeded. Check your plan and billing."),
            "",
            True,
        ),
        (
            "codex",
            1,
            f"{QUOTED}\n{failed_events('bad request: context window')}",
            "cat train.log\ninsufficient_quota\nERROR: sandbox failed",
            False,
        ),
        ("codex", 1, QUOTED, "ERROR: windows sandbox setup failed", False),
        (
            "codex",
            1,
            failed_events("429 rate_limit_error, retry in 2s"),
            "",
            False,
        ),
        (
            "claude-code",
            1,
            json.dumps(
                {"is_error": True, "result": "You've hit your weekly limit"}
            ),
            "",
            True,
        ),
        (
            "claude-code",
            1,
            json.dumps(
                {
                    "is_error": True,
                    "result": 'API Error: 429 {"type":"rate_limit_error"}',
                }
            ),
            "",
            False,
        ),
        (
            "claude-code",
            0,
            json.dumps(
                {
                    "subtype": "error_max_turns",
                    "result": "The log says insufficient_quota.",
                }
            ),
            "",
            False,
        ),
        ("claude-code", 1, "You've hit your context window limit", "", False),
        (
            "antigravity",
            1,
            json.dumps({"status": "ERROR", "error": "Individual quota"}),
            "",
            True,
        ),
        (
            "antigravity",
            0,
            json.dumps(
                {
                    "status": "ERROR",
                    "error": "RESOURCE_EXHAUSTED: MODEL_CAPACITY_EXHAUSTED",
                    "response": "The log says insufficient_quota.",
                }
            ),
            "",
            False,
        ),
    ],
)
def test_quota_is_read_from_the_final_error_only(
    tmp_path, monkeypatch, reviewer, code, stdout, stderr, full
):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    module = importlib.import_module("review")
    done = subprocess.CompletedProcess([], code, stdout, stderr)
    monkeypatch.setattr(module.shutil, "which", lambda name: name)
    monkeypatch.setattr(module.subprocess, "run", lambda *_, **__: done)
    with pytest.raises(ValueError) as caught:
        module._invoke(reviewer, tmp_path, None, 1)
    assert isinstance(caught.value, module.QuotaError) is full


def test_compare_never_falls_back_to_a_target_author(
    review, monkeypatch, tmp_path
):
    peer = tmp_path / "peer"
    init_repo(peer)
    with monkeypatch.context() as context:
        context.chdir(peer)
        assert review.main(["register", NAME, "--by", "codex"]) == 0
    assert review.main(["register", NAME, "--by", "claude-code"]) == 0
    invoke, calls = quota_full("antigravity")
    monkeypatch.setattr(review, "_invoke", invoke)
    args = ["compare", NAME, "--stage", "pre-run", "--peer", str(peer), NAME]
    assert review.main(args) == 1
    assert [reviewer for reviewer, _ in calls] == ["antigravity"]


def test_codex_reviewer_runs_read_only(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    module = importlib.import_module("review")
    workspace = tmp_path / "audit"
    workspace.mkdir()
    seen = {}

    def run(cmd, **options):
        seen.update(cmd=cmd, **options)
        path = Path(cmd[cmd.index("--output-last-message") + 1])
        assert not path.is_relative_to(workspace)
        write(path, "report")
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr(module.shutil, "which", lambda name: name)
    monkeypatch.setattr(module.subprocess, "run", run)
    assert module._invoke("codex", workspace, None, 1)[0] == "report"
    cmd = seen["cmd"]
    assert cmd[cmd.index("--sandbox") + 1] == "read-only"
    assert {"--ephemeral", "--ignore-user-config"} <= set(cmd)
    assert "REVIEW.md" in seen["input"]
    assert seen["env"]["EXPERIMENT_REVIEW_CHILD"] == "1"


@pytest.mark.parametrize("stage", ["pre-run", "post-run"])
def test_launcher_refuses_a_fourth_review(review, monkeypatch, stage):
    high = REPORT.replace("### High\nNone", "### High\n- [High 1] Gap")
    monkeypatch.setattr(review, "_invoke", lambda *_: (high, "fake"))
    write(RUN / "run.json", "{}")
    assert review.main(["register", NAME, "--by", "codex"]) == 0
    recheck = ["recheck", NAME, "--stage", stage]
    assert review.main([stage, NAME]) == 2
    assert review.main(recheck) == 2
    assert review.main(recheck) == 2
    assert review.main(recheck) == 1
    assert review.main([stage, NAME]) == 1
    assert review.main(["history", NAME, "--stage", stage, "--reset"]) == 0
    assert review.main(recheck) == 2


def test_issues_are_tracked_across_rounds(review, monkeypatch):
    def report(*bullets):
        body = "\n".join(bullets) or "None"
        return REPORT.replace("### High\nNone", f"### High\n{body}")

    def answer(text):
        def invoke(reviewer, workspace, *_):
            if (workspace / "previous.md").exists():
                issues = (workspace / "issues.md").read_text(encoding="utf8")
                assert "Leaky split" in issues
            return text, "fake"

        monkeypatch.setattr(review, "_invoke", invoke)

    assert review.main(["register", NAME, "--by", "codex"]) == 0
    answer(report("- [High 1] Leaky split", "- [High 2] Wrong seed"))
    review.main(["pre-run", NAME])
    answer(report("- [High 2] Wrong seed", "- [High 3] New bug"))
    review.main(["recheck", NAME, "--stage", "pre-run"])
    issues = (RECORDS / "issues.md").read_text(encoding="utf8")
    assert "| 2 | antigravity | BLOCKED | High 3 | High 2 | High 1 |" in issues
    assert "| High 1 | Leaky split | 1 | Not listed |" in issues
    assert "| High 2 | Wrong seed | 1, 2 | Listed |" in issues


def test_approved_amendment_is_recorded_once(review, monkeypatch):
    assert review.main(["register", NAME, "--by", "codex"]) == 0
    assert review.main(["amend", NAME, "--reason", "user ok"]) == 1
    write(PLAN, "Use seed 43.")
    assert review.main(["amend", NAME]) == 1
    assert review.main(["amend", NAME, "--reason", "user ok"]) == 0

    def inspect(reviewer, workspace, *_):
        target = workspace / "target-1"
        approved = (target / "approved-plan.md").read_text(encoding="utf8")
        original = (target / "original-plan.md").read_text(encoding="utf8")
        assert (approved, original) == ("Use seed 43.", "Use seed 42.")
        assert "user ok" in (target / "amendments.json").read_text()
        return REPORT, "fake"

    monkeypatch.setattr(review, "_invoke", inspect)
    assert review.main(["pre-run", NAME]) == 0
