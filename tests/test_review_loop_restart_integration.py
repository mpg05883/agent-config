"""Randomized restarts of the review loop against the real launcher.

The workflow runs under node. Its history and review agents are answered by
running the launcher it names, with only the reviewer CLI faked.
"""

import importlib
import json
import os
import random
import re
import shlex
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/review-experiment/scripts/review_loop.js"
SCRIPTS = SCRIPT.parent
NAME = "2026-12-25_sample"
PLAN = f"notes/writeups/{NAME}.md"
pytestmark = pytest.mark.skipif(
    shutil.which("node") is None, reason="node is not installed"
)

HARNESS = """
const fs = require('fs')
const readline = require('readline')
const lines = readline.createInterface({ input: process.stdin })
  [Symbol.asyncIterator]()
const next = async () => JSON.parse((await lines.next()).value)
const main = async () => {
  const source = fs.readFileSync(process.argv[1], 'utf8')
    .replace('export const', 'const')
  const AsyncFunction = Object.getPrototypeOf(async () => {}).constructor
  const run = new AsyncFunction('args', 'agent', 'log', 'phase', source)
  const agent = async (prompt, options) => {
    console.log(JSON.stringify({ phase: options.phase, prompt }))
    return next()
  }
  const result = await run(await next(), agent, () => {}, () => {})
  console.log(JSON.stringify({ result }))
  process.exit(0)
}
main()
"""


def report(findings):
    body = "".join(
        f"### {tier}\n" + ("\n".join(found) or "None") + "\n"
        for tier, found in findings.items()
    )
    return (
        "## 1. Executive verdict\nSample.\n## 2. Findings by severity\n"
        f"{body}## 3. Experiment plan coverage\nSeed.\n"
        "## 4. Cross-experiment findings\nNone.\n"
        "## 5. Verification performed\nRead.\n"
        "## 6. Recommended next steps\nNone.\nVerdict: READY\n"
    )


def random_report(rng):
    def bullets(tier, chance):
        return [f"- [{tier} 1] x"] if rng.random() < chance else []

    return report(
        {
            "Critical": bullets("Critical", 0.03),
            "High": bullets("High", 0.25),
            "Medium": bullets("Medium", 0.35),
            "Low": bullets("Low", 0.3),
        }
    )


@pytest.fixture
def launcher(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    monkeypatch.delenv("EXPERIMENT_REVIEW_CHILD", raising=False)
    module = importlib.import_module("review")
    root = tmp_path / "repo"
    root.mkdir()

    def git(*args):
        subprocess.run(["git", *args], cwd=root, check=True)

    git("init", "-q", "-b", "main")
    git("config", "user.email", "test@example.org")
    git("config", "user.name", "Test")
    git("config", "commit.gpgsign", "false")
    (root / PLAN).parent.mkdir(parents=True)
    (root / PLAN).write_text("Use seed 42.", encoding="utf8")
    git("add", "-f", PLAN)
    git("commit", "-qm", "baseline")
    git("switch", "-qc", "exp/sample")
    monkeypatch.chdir(root)
    assert module.main(["register", NAME, "--by", "codex"]) == 0
    return module


def new_run(number):
    """Write a full run whose manifest is newer than the earlier ones."""
    folder = Path("experiments") / NAME / f"results/full/run{number}"
    folder.mkdir(parents=True)
    (folder / "run.json").write_text("{}", encoding="utf8")
    stamp = (1_700_000_000 + number) * 10**9
    os.utime(folder / "run.json", ns=(stamp, stamp))


def run_launcher(module, prompt, capsys, rng, monkeypatch):
    """Execute the command in an agent prompt and return the agent reply."""
    command = prompt.split("Command: ")[1].split("\n")[0]
    argv = shlex.split(command)[2:]
    text = random_report(rng)
    monkeypatch.setattr(module, "_invoke", lambda *_: (text, "fake"))
    capsys.readouterr()
    code = module.main(argv)
    out = capsys.readouterr().out
    if argv[0] == "history":
        assert code == 0
        return json.loads(out)
    assert code in (0, 2), (argv, out)
    path = Path(re.findall(r"(?:READY|CAVEATS|BLOCKED) (.*)", out)[-1])
    receipt = json.loads((path.parent / "receipt.json").read_bytes())
    return {
        "exit_code": code,
        "report_path": str(path),
        "verdict": receipt["verdict"],
        "findings": receipt["findings"],
        "error": "",
        "plan": receipt["plan"],
        "results": receipt["results"] or "",
        "changed_waivers": receipt["changed_waivers"],
        "resolved": [],
    }


def run_loop(module, args, capsys, rng, monkeypatch):
    process = subprocess.Popen(
        ["node", "-e", HARNESS, str(SCRIPT)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    )

    def send(value):
        process.stdin.write(json.dumps(value) + "\n")
        process.stdin.flush()

    send(args)
    reviewed = []
    while True:
        message = json.loads(process.stdout.readline())
        if "result" in message:
            process.wait(timeout=30)
            return message["result"], reviewed
        phase, prompt = message["phase"], message["prompt"]
        if phase in ("History", "Review"):
            reply = run_launcher(module, prompt, capsys, rng, monkeypatch)
            if phase == "Review":
                reviewed.append(reply)
        elif phase == "Triage":
            todo = prompt.split("for each of: ")[1].split(".\n")[0]
            reply = {
                "decisions": [
                    {
                        "finding": i,
                        "summary": "s",
                        "action": "fix" if rng.random() > 0.2 else "ask_user",
                        "why": "w",
                    }
                    for i in todo.split(", ")
                ]
            }
        elif phase == "Fix":
            todo = prompt.split("nothing else: ")[1].split(".\n")[0]
            reply = {
                "commit": "abc1234",
                "files": ["plots.py"],
                "changes": [
                    {
                        "finding": i,
                        "change": "c",
                        "rerun": "none",
                        "fixed": True,
                    }
                    for i in todo.split(", ")
                ],
                "blocker": "",
                "results": "",
            }
        else:
            reply = {"path": "log.md"}
        send(reply)


@pytest.mark.parametrize("seed", range(4))
def test_restarts_keep_the_cap_and_review_the_newest_run(
    launcher, capsys, monkeypatch, seed
):
    rng = random.Random(seed)
    args = {"name": NAME, "stage": "post-run", "worktree": "."}
    newest = 0
    new_run(newest)
    unclean = 0
    for _ in range(8):
        if rng.random() < 0.5:
            newest += 1
            new_run(newest)
        result, reviewed = run_loop(launcher, args, capsys, rng, monkeypatch)
        for review in reviewed:
            assert review["results"] == f"full/run{newest}"
            findings = review["findings"]
            clean = review["verdict"] != "BLOCKED" and not (
                findings["Critical"] or findings["High"] or findings["Medium"]
            )
            unclean = 0 if clean else unclean + 1
            assert unclean <= 3
        if reviewed:
            assert (result["status"] == "passed") == (unclean == 0)
        else:
            assert unclean == 3
            args = {**args, "resetCount": True}
            run_loop(launcher, args, capsys, rng, monkeypatch)
            return
