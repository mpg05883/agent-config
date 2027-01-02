"""Run the review loop workflow under node with scripted agent replies."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPT = (
    Path(__file__).parents[1]
    / "skills/review-experiment/scripts/review_loop.js"
)
NAME = "2026-01-01_demo"
pytestmark = pytest.mark.skipif(
    shutil.which("node") is None, reason="node is not installed"
)

HARNESS = """
const fs = require('fs')
const [script, scenario] = process.argv.slice(1)
const { args, replies, history } = JSON.parse(scenario)
const calls = []
const agent = async (prompt, options) => {
  if (options.phase === 'History') {
    calls.history = prompt
    return history
  }
  calls.push({ prompt, label: options.label })
  if (options.phase === 'Log') return { path: 'log.md' }
  return replies.shift()
}
const source = fs.readFileSync(script, 'utf8').replace('export const', 'const')
const AsyncFunction = Object.getPrototypeOf(async () => {}).constructor
new AsyncFunction('args', 'agent', 'log', 'phase', source)(
  args, agent, () => {}, () => {},
).then((result) => console.log(
  JSON.stringify({ result, calls, asked: calls.history }),
))
"""


def run_loop(replies, used=0, prior=False, history=None, **extra):
    """Return the workflow result and the agent calls it made."""
    args = {"name": NAME, "stage": "post-run", "worktree": "/wt", **extra}
    completed = subprocess.run(
        [
            "node",
            "-e",
            HARNESS,
            str(SCRIPT),
            json.dumps(
                {
                    "args": args,
                    "replies": replies,
                    "history": {
                        "reviews": used,
                        "has_report": prior or used > 0,
                        "report": "old.md" if used else "",
                        "error": "",
                        **(history or {}),
                    },
                }
            ),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    output = json.loads(completed.stdout)
    result = {**output["result"], "asked": output.get("asked", "")}
    return result, output["calls"]


def review(verdict="BLOCKED", exit_code=2, error="", **findings):
    tiers = ("Critical", "High", "Medium", "Low")
    return {
        "exit_code": exit_code,
        "report_path": "review.md",
        "verdict": verdict,
        "findings": {t: findings.get(t, []) for t in tiers},
        "error": error,
        "plan": f"notes/writeups/{NAME}.md",
        "results": "full/a",
        "changed_waivers": [],
        "resolved": [],
    }


def triage(action="fix", finding="High 1"):
    return {
        "decisions": [
            {
                "finding": finding,
                "summary": "chart ignores dates",
                "action": action,
                "why": "changes a threshold",
            }
        ]
    }


def fix(files=("plots.py",), finding="High 1", blocker="", results=""):
    return {
        "commit": "a1b2c3d",
        "files": list(files),
        "changes": [
            {
                "finding": finding,
                "change": "Grouped by date",
                "rerun": "plots",
                "fixed": True,
            }
        ],
        "blocker": blocker,
        "results": results,
    }


BLOCKED = review(High=["High 1"])
CLEAN = review(verdict="READY", exit_code=0, Low=["Low 1"])
CLEAN["resolved"] = ["High 1"]


def labels(calls):
    return [c["label"] for c in calls]


def test_clean_first_review_passes_without_fixes():
    result, calls = run_loop([CLEAN])
    assert result["status"] == "passed"
    assert labels(calls) == ["review round 1", "save round log"]


def test_medium_findings_are_listed_not_fixed():
    medium = review(verdict="CAVEATS", exit_code=0, Medium=["Medium 1"])
    result, calls = run_loop([medium])
    assert result["status"] == "passed"
    assert result["medium"] == ["Medium 1"]
    assert "Medium findings left for you: Medium 1" in calls[-1]["prompt"]
    assert labels(calls) == ["review round 1", "save round log"]


MIXED = review(High=["High 1"], Medium=["Medium 1", "Medium 2"])


def test_easy_medium_is_fixed_alongside_a_high():
    decisions = triage()["decisions"]
    decisions += triage(finding="Medium 1")["decisions"]
    decisions += triage("ask_user", finding="Medium 2")["decisions"]
    done = fix()
    done["changes"] += fix(finding="Medium 1")["changes"]
    result, calls = run_loop([MIXED, {"decisions": decisions}, done, CLEAN])
    assert result["status"] == "passed"
    assert "nothing else: High 1, Medium 1." in calls[2]["prompt"]
    assert "| Medium 1" in result["table"]
    assert "Medium 2" not in result["table"]


def test_failed_medium_fix_does_not_stop_the_loop():
    decisions = triage()["decisions"]
    decisions += triage(finding="Medium 1")["decisions"]
    result, _ = run_loop([MIXED, {"decisions": decisions}, fix(), CLEAN])
    assert result["status"] == "passed"
    assert "No note from the fixer" in result["table"]


def test_fixed_finding_passes_and_is_reported():
    result, calls = run_loop([BLOCKED, triage(), fix(), CLEAN])
    assert result["status"] == "passed"
    assert "Grouped by date" in result["table"]
    assert "plots.py (a1b2c3d)" in result["table"]
    assert "| Cleared |" in result["table"]
    reviews = [c for c in calls if c["label"].startswith("review")]
    assert f"post-run '{NAME}'" in reviews[0]["prompt"]
    assert f"recheck '{NAME}' --stage post-run" in reviews[1]["prompt"]


def test_stops_after_three_reviews_with_findings_left():
    step = [BLOCKED, triage(), fix()]
    result, calls = run_loop([*step, *step, BLOCKED])
    assert result["status"] == "stopped"
    assert "after 3 reviews" in result["reason"]
    assert sum(c["label"].startswith("review") for c in calls) == 3
    assert sum(c["label"].startswith("fix") for c in calls) == 2
    assert "Still open" in result["table"]


@pytest.mark.parametrize(
    ("replies", "reason"),
    [
        ([review(Critical=["Critical 1"])], "Critical finding"),
        ([review(exit_code=1, error="agy missing")], "agy missing"),
        ([review()], "without a High"),
        ([BLOCKED, triage("ask_user")], "changes a threshold"),
        ([BLOCKED, {"decisions": []}], "no decision returned"),
    ],
)
def test_stops_before_any_fix(replies, reason):
    result, calls = run_loop(replies)
    assert result["status"] == "stopped"
    assert reason in result["reason"]
    assert not any(c["label"].startswith("fix") for c in calls)


@pytest.mark.parametrize(
    ("reply", "reason"),
    [
        (fix(files=[f"notes/writeups/{NAME}.md"]), "protected files"),
        (fix(files=["data/raw/x.csv"]), "protected files"),
        (fix(blocker="tests failed"), "tests failed"),
        (fix(finding="High 2"), "Fix incomplete"),
        (None, "Fix agent failed"),
    ],
)
def test_bad_fix_stops_the_loop(reply, reason):
    result, calls = run_loop([BLOCKED, triage(), reply])
    assert result["status"] == "stopped"
    assert reason in result["reason"]
    assert sum(c["label"].startswith("review") for c in calls) == 1


def test_user_waiver_is_passed_to_recheck_and_not_fixed():
    waived = review(verdict="CAVEATS", exit_code=0, High=["High 1"])
    result, calls = run_loop(
        [waived], acceptHigh=["High 1"], reason="accepted by user"
    )
    assert result["status"] == "passed"
    assert "--accept-high 'High 1'" in calls[0]["prompt"]
    assert "recheck" in calls[0]["prompt"]


def test_registered_plan_is_named_and_protected():
    plan = "docs/approved_plan.md"
    blocked = {**BLOCKED, "plan": plan}
    result, calls = run_loop([blocked, triage(), fix(files=[plan])])
    assert result["status"] == "stopped"
    assert "protected files" in result["reason"]
    for call in calls[1:3]:
        assert f"Approved plan: {plan}" in call["prompt"]


def test_review_without_a_plan_stops():
    result, _ = run_loop([{**CLEAN, "plan": ""}])
    assert result["status"] == "stopped"


@pytest.mark.parametrize(
    ("rerun_into", "rechecked"), [("", "full/a"), ("full/b", "full/b")]
)
def test_post_run_pins_the_reviewed_results(rerun_into, rechecked):
    replies = [BLOCKED, triage(), fix(results=rerun_into), CLEAN]
    _, calls = run_loop(replies, results=".")
    reviews = [c for c in calls if c["label"].startswith("review")]
    assert "--results '.'" in reviews[0]["prompt"]
    assert f"--results '{rechecked}'" in reviews[1]["prompt"]


def test_pre_run_never_passes_results():
    _, calls = run_loop([CLEAN], stage="pre-run", results=".")
    assert "--results" not in calls[0]["prompt"]


def test_fix_agent_is_told_not_to_spend():
    _, calls = run_loop([BLOCKED, triage(), fix(), CLEAN])
    assert "new paid API spend" in calls[2]["prompt"]


def test_changed_waived_finding_stops_before_any_fix():
    changed = review(High=["High 1"], Medium=["Medium 1"])
    changed["changed_waivers"] = ["High 1"]
    result, calls = run_loop(
        [changed], acceptHigh=["High 1"], reason="accepted by user"
    )
    assert result["status"] == "stopped"
    assert "High 1" in result["reason"]
    assert not any(c["label"].startswith("fix") for c in calls)


@pytest.mark.parametrize(
    "recheck",
    [
        review(verdict="CAVEATS", exit_code=0, Medium=["Medium 2"]),
        review(Critical=["Critical 1"]),
        review(verdict="READY", exit_code=0, Low=["Low 2"]),
    ],
)
def test_finding_not_marked_resolved_is_not_cleared(recheck):
    replies = [BLOCKED, triage(), fix(), recheck]
    replies += [triage(finding="Medium 2"), fix(finding="Medium 2"), CLEAN]
    result, _ = run_loop(replies)
    first_row = result["table"].splitlines()[2]
    assert "Cleared" not in first_row
    assert "Not confirmed" in first_row


def test_dead_fix_agent_is_not_reported_as_unchanged():
    result, _ = run_loop([BLOCKED, triage(), None])
    assert "Nothing changed" not in result["table"]
    assert "check the worktree" in result["table"]


def test_incomplete_fix_still_reports_its_commit_and_files():
    reply = {**fix(blocker="tests failed"), "changes": []}
    result, _ = run_loop([BLOCKED, triage(), reply])
    assert "plots.py (a1b2c3d)" in result["table"]
    assert "a1b2c3d" in result["reason"]


def test_failed_review_does_not_claim_there_are_no_findings():
    result, _ = run_loop([review(exit_code=1, error="agy missing")])
    assert result["table"] == "No review completed."


def test_waived_high_is_named_not_hidden():
    waived = review(verdict="CAVEATS", exit_code=0, High=["High 1"])
    result, _ = run_loop([waived], acceptHigh=["High 1"], reason="ok")
    assert "Waived: High 1" in result["table"]
    assert "unwaived" in result["reason"]


def test_restarted_loop_rechecks_and_keeps_the_count():
    result, calls = run_loop([BLOCKED], used=2)
    assert f"recheck '{NAME}' --stage post-run" in calls[0]["prompt"]
    assert result["status"] == "stopped"
    assert "after 3 reviews" in result["reason"]


def test_used_up_review_limit_stops_without_a_review():
    result, calls = run_loop([], used=3)
    assert result["status"] == "stopped"
    assert "resetCount" in result["reason"]
    assert labels(calls) == ["save round log"]


def test_user_waiver_allows_another_review():
    reply = {**CLEAN, "findings": review(High=[])["findings"]}
    result, calls = run_loop(
        [reply], used=3, acceptHigh=["High 1"], reason="ok"
    )
    assert result["status"] == "passed"
    assert "recheck" in calls[0]["prompt"]


@pytest.mark.parametrize(("extra", "asked"), [({}, False), (True, True)])
def test_reset_is_recorded_by_the_launcher(extra, asked):
    args = {"resetCount": True} if extra else {}
    result, _ = run_loop([CLEAN], prior=True, **args)
    assert ("--reset" in result["asked"]) is asked


def test_failed_history_command_stops_the_loop():
    result, calls = run_loop([], history={"error": "bad receipt"})
    assert result["status"] == "stopped"
    assert "bad receipt" in result["reason"]
    assert labels(calls) == ["save round log"]


def test_used_up_limit_still_names_the_latest_report():
    result, _ = run_loop([], used=3)
    assert result["report"] == "old.md"


def test_uncommitted_edits_are_listed():
    reply = {**fix(blocker="tests failed"), "changes": [], "commit": ""}
    result, _ = run_loop([BLOCKED, triage(), reply])
    assert "plots.py (not committed)" in result["table"]
    assert "plots.py" in result["reason"]


def test_changed_waiver_is_shown_as_open_not_waived():
    changed = review(High=["High 1"])
    changed["changed_waivers"] = ["High 1"]
    result, _ = run_loop([changed], acceptHigh=["High 1"], reason="ok")
    assert "Waived: High 1" not in result["table"]
    assert "| High 1 |" in result["table"]


def test_critical_only_stop_names_the_critical_in_the_table():
    result, _ = run_loop([review(Critical=["Critical 1"])])
    assert "Critical 1" in result["table"]


def test_review_output_is_kept_out_of_the_worktree():
    _, calls = run_loop([CLEAN])
    assert "mktemp -d" in calls[0]["prompt"]
    assert "never inside the worktree" in calls[0]["prompt"]


@pytest.mark.skipif(shutil.which("bash") is None, reason="bash is needed")
def test_waiver_reason_reaches_the_launcher_unchanged(tmp_path):
    reason = """it's $HOME `echo no` "quoted" 100% \\ ok"""
    waived = review(verdict="CAVEATS", exit_code=0, High=["High 1"])
    _, calls = run_loop([waived], acceptHigh=["High 1"], reason=reason)
    command = (
        calls[0]["prompt"].split("Command: ")[1].split("\nRun it with")[0]
    )
    script = tmp_path / "echo.sh"
    script.write_text(
        'python() { printf "%s\\0" "$@"; }\n' + command + "\n",
        encoding="utf-8",
        newline="\n",
    )
    output = subprocess.run(
        [shutil.which("bash"), script.name],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    ).stdout.split("\0")
    assert output[output.index("--reason") + 1] == reason
