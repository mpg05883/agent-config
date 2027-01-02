"""Randomized invariants of the review loop workflow, run under node."""

import json
import random
import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPT = (
    Path(__file__).parents[1]
    / "skills/review-experiment/scripts/review_loop.js"
)
pytestmark = pytest.mark.skipif(
    shutil.which("node") is None, reason="node is not installed"
)

HARNESS = """
const fs = require('fs')
const source = fs.readFileSync(process.argv[1], 'utf8')
  .replace('export const', 'const')
const AsyncFunction = Object.getPrototypeOf(async () => {}).constructor
const run = new AsyncFunction('args', 'agent', 'log', 'phase', source)
const main = async () => {
  const output = []
  for (const { args, replies } of JSON.parse(fs.readFileSync(0, 'utf8'))) {
    const calls = []
    const agent = async (prompt, options) => {
      if (options.phase === 'History') {
        return { reviews: 0, has_report: false, report: '', error: '' }
      }
      if (options.phase === 'Log') return { path: 'log.md' }
      const reply = replies[options.phase].shift()
      calls.push({ phase: options.phase, prompt, reply })
      return reply
    }
    const result = await run(args, agent, () => {}, () => {})
    output.push({ result, calls })
  }
  console.log(JSON.stringify(output))
}
main()
"""


def ids(rng, tier, chance):
    return [f"{tier} {n}" for n in (1, 2) if rng.random() < chance]


def review(rng):
    if rng.random() < 0.05:
        return None
    findings = {
        "Critical": ids(rng, "Critical", 0.04),
        "High": ids(rng, "High", 0.3),
        "Medium": ids(rng, "Medium", 0.3),
        "Low": ids(rng, "Low", 0.3),
    }
    blocked = findings["Critical"] or findings["High"] or rng.random() < 0.1
    verdict = "BLOCKED" if blocked else "CAVEATS"
    failed = rng.random() < 0.05
    changed = "High 1" in findings["High"] and rng.random() < 0.1
    return {
        "exit_code": 1 if failed else 2 if blocked else 0,
        "report_path": "review.md",
        "verdict": verdict,
        "findings": findings,
        "error": "unavailable" if failed else "",
        "plan": "docs/plan.md",
        "results": "",
        "changed_waivers": ["High 1"] if changed else [],
        "resolved": [],
    }


def open_ids(reply, waived):
    found = reply["findings"]["High"]
    # A changed finding loses its waiver.
    covered = set(waived) - set(reply["changed_waivers"])
    return [i for i in found if i not in covered]


def scenario(rng):
    """Script replies so that triage and fix mostly cover the open IDs."""
    waived = ["High 1"] if rng.random() < 0.2 else []
    replies = {"Review": [], "Triage": [], "Fix": []}
    for _ in range(3):
        reply = review(rng)
        if reply and not waived:
            reply["changed_waivers"] = []
        replies["Review"].append(reply)
        todo = open_ids(reply, waived) if reply else []
        mediums = reply["findings"]["Medium"] if reply else []
        replies["Triage"].append(
            {
                "decisions": [
                    {
                        "finding": i,
                        "summary": "a | b\nc",
                        "action": "ask_user" if rng.random() < 0.05 else "fix",
                        "why": "why",
                    }
                    for i in todo + mediums
                    if rng.random() > 0.03
                ]
            }
        )
        protected = rng.random() < 0.05
        path = rng.choice(["data/x.csv", "docs/plan.md"])
        replies["Fix"].append(
            {
                "commit": "" if rng.random() < 0.03 else "a1b2c3d",
                "files": [path if protected else "plots.py"],
                "changes": [
                    {
                        "finding": i,
                        "change": "x | y",
                        "rerun": "none",
                        "fixed": rng.random() > 0.03,
                    }
                    for i in todo + mediums
                ],
                "blocker": "no" if rng.random() < 0.03 else "",
                "results": "",
            }
        )
    args = {"name": "2026-01-01_demo", "stage": "pre-run", "worktree": "/wt"}
    if waived:
        args.update(acceptHigh=waived, reason="ok")
    return {"args": args, "replies": replies}


def test_loop_invariants_hold_for_random_reviews():
    rng = random.Random(0)
    scenarios = [scenario(rng) for _ in range(3000)]
    completed = subprocess.run(
        ["node", "-e", HARNESS, str(SCRIPT)],
        input=json.dumps(scenarios),
        capture_output=True,
        text=True,
        check=True,
    )
    outputs = json.loads(completed.stdout)
    seen = set()
    for index, (case, output) in enumerate(
        zip(scenarios, outputs, strict=True)
    ):
        result, calls = output["result"], output["calls"]
        waived = case["args"].get("acceptHigh", [])
        phases = [c["phase"] for c in calls]
        seen.add((result["status"], phases.count("Review")))
        assert phases.count("Review") <= 3, index
        assert phases.count("Fix") <= 2, index
        last = [c["reply"] for c in calls if c["phase"] == "Review"][-1]
        if result["status"] == "passed":
            assert last["exit_code"] in (0, 2), index
            assert last["verdict"] != "BLOCKED", index
            assert not last["findings"]["Critical"], index
            assert not last["changed_waivers"], index
            assert not open_ids(last, waived), index
        for position, call in enumerate(calls):
            reply = call["reply"]
            if call["phase"] == "Review" and (
                reply is None
                or reply["error"]
                or reply["findings"]["Critical"]
                or reply["changed_waivers"]
            ):
                assert position == len(calls) - 1, index
                assert result["status"] == "stopped", index
            if call["phase"] == "Fix":
                decisions = calls[position - 1]["reply"]["decisions"]
                todo = open_ids(calls[position - 2]["reply"], waived)
                fixable = {
                    d["finding"] for d in decisions if d["action"] == "fix"
                }
                earlier = calls[position - 2]["reply"]["findings"]
                mediums = set(earlier["Medium"])
                assert set(todo) == fixable - mediums, index
        rows = result["table"].splitlines()[2:]
        expected = [
            (str(entry["round"]), i)
            for entry in result["rounds"]
            for i in entry["open"] + entry["extra"]
        ]
        assert len(rows) == len(expected), index
        for row, (number, finding) in zip(rows, expected, strict=True):
            cells = [c.strip() for c in row.strip("|").split("|")]
            assert len(cells) == 6, index
            assert cells[0] == number, index
            assert cells[1].split(":")[0] == finding, index
            entry = result["rounds"][int(number) - 1]
            assert finding not in entry["waived"], index
    assert {("passed", n) for n in (1, 2, 3)} <= seen
    assert {("stopped", n) for n in (1, 2, 3)} <= seen
