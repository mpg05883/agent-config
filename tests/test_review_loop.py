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
const { args, replies } = JSON.parse(scenario)
const calls = []
const agent = async (prompt, options) => {
  calls.push({ prompt, label: options.label })
  if (options.phase === 'Log') return { path: 'log.md' }
  return replies.shift()
}
const source = fs.readFileSync(script, 'utf8').replace('export const', 'const')
const AsyncFunction = Object.getPrototypeOf(async () => {}).constructor
new AsyncFunction('args', 'agent', 'log', 'phase', source)(
  args, agent, () => {}, () => {},
).then((result) => console.log(JSON.stringify({ result, calls })))
"""


def run_loop(replies, **extra):
    """Return the workflow result and the agent calls it made."""
    args = {"name": NAME, "stage": "post-run", "worktree": "/wt", **extra}
    completed = subprocess.run(
        [
            "node",
            "-e",
            HARNESS,
            str(SCRIPT),
            json.dumps({"args": args, "replies": replies}),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    output = json.loads(completed.stdout)
    return output["result"], output["calls"]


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


def labels(calls):
    return [c["label"] for c in calls]


def test_clean_first_review_passes_without_fixes():
    result, calls = run_loop([CLEAN])
    assert result["status"] == "passed"
    assert labels(calls) == ["review round 1", "save round log"]


def test_fixed_finding_passes_and_is_reported():
    result, calls = run_loop([BLOCKED, triage(), fix(), CLEAN])
    assert result["status"] == "passed"
    assert "Grouped by date" in result["table"]
    assert "plots.py (a1b2c3d)" in result["table"]
    assert "| Cleared |" in result["table"]
    reviews = [c for c in calls if c["label"].startswith("review")]
    assert f"post-run {NAME}" in reviews[0]["prompt"]
    assert f"recheck {NAME} --stage post-run" in reviews[1]["prompt"]


def test_stops_after_three_reviews_with_findings_left():
    medium = review(verdict="CAVEATS", exit_code=0, Medium=["Medium 1"])
    step = [medium, triage(finding="Medium 1"), fix(finding="Medium 1")]
    result, calls = run_loop([*step, *step, medium])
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
        ([review()], "without a High or Medium"),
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
    assert '--accept-high "High 1"' in calls[0]["prompt"]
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
    assert '--results "."' in reviews[0]["prompt"]
    assert f'--results "{rechecked}"' in reviews[1]["prompt"]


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
