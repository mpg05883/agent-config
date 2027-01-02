"""Randomized invariants of reviewer fallback, the review cap and issues.md."""

import importlib
import itertools
import random
import re
import subprocess
from pathlib import Path

import pytest

SCRIPTS = (
    Path(__file__).resolve().parents[1] / "skills/review-experiment/scripts"
)
NAME = "2026-12-25_sample"
PLAN = Path("notes/writeups") / f"{NAME}.md"
RECORDS = Path("experiments") / NAME / "results/reviews/exp%2Fsample"
AGENTS = ("antigravity", "claude-code", "codex")
TIERS = ("Critical", "High", "Medium", "Low")


def report(ids):
    parts = [
        "## 1. Executive verdict",
        "Summary.",
        "## 2. Findings by severity",
    ]
    for tier in TIERS:
        found = [f"- [{i}] Title of {i}" for i in ids if i.startswith(tier)]
        parts += [f"### {tier}", *(found or ["None"])]
    for number, title in enumerate(
        (
            "Experiment plan coverage",
            "Cross-experiment findings",
            "Verification performed",
            "Recommended next steps",
        ),
        3,
    ):
        parts += [f"## {number}. {title}", "Text."]
    return "\n".join([*parts, "Verdict: READY"])


@pytest.fixture
def review(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    monkeypatch.delenv("EXPERIMENT_REVIEW_CHILD", raising=False)
    module = importlib.import_module("review")
    root = tmp_path / "repo"
    (root / PLAN.parent).mkdir(parents=True)
    (root / PLAN).write_text("Use seed 42.", encoding="utf8")

    def git(*args):
        subprocess.run(["git", *args], cwd=root, check=True)

    git("init", "-q", "-b", "main")
    git("config", "user.email", "test@example.org")
    git("config", "user.name", "Test")
    git("config", "commit.gpgsign", "false")
    git("add", "-f", str(PLAN))
    git("commit", "-qm", "baseline")
    git("switch", "-qc", "exp/sample")
    monkeypatch.chdir(root)
    return module


@pytest.mark.parametrize("implementer", AGENTS)
def test_fallback_follows_the_quota_prefix(review, monkeypatch, implementer):
    others = [a for a in AGENTS if a != implementer]
    assert review.main(["register", NAME, "--by", implementer]) == 0
    chain = review.CHAINS[implementer]
    assert set(chain) == set(AGENTS)
    assert chain[-1] == implementer
    assert set(chain[:2]) == set(others)
    outcomes = ("ok", "quota", "broken")
    for case in itertools.product(outcomes, repeat=3):
        behaviour = dict(zip(chain, case, strict=True))
        calls = []

        def invoke(reviewer, *_, behaviour=behaviour, calls=calls):
            calls.append(reviewer)
            if behaviour[reviewer] == "quota":
                raise review.QuotaError("full")
            if behaviour[reviewer] == "broken":
                raise ValueError("broken")
            return report([]), "fake"

        monkeypatch.setattr(review, "_invoke", invoke)
        code = review.main(["pre-run", NAME])
        stop = next((i for i, o in enumerate(case) if o != "quota"), 2)
        assert calls == list(chain[: stop + 1]), case
        passed = case[stop] == "ok"
        assert code == (0 if passed else 1), case
        assert review.main(["check", NAME, "--stage", "pre-run"]) == (
            0 if passed else 1
        ), case


@pytest.mark.parametrize("seed", range(4))
def test_cap_matches_a_model_for_random_sequences(review, monkeypatch, seed):
    rng = random.Random(seed)
    assert review.main(["register", NAME, "--by", "codex"]) == 0
    (Path("experiments") / NAME / "results/full/t").mkdir(parents=True)
    (Path("experiments") / NAME / "results/full/t/run.json").write_text("{}")
    count = {"pre-run": 0, "post-run": 0}
    started = set()
    for step in range(30):
        stage = rng.choice(list(count))
        if rng.random() < 0.1:
            argv = ["history", NAME, "--stage", stage, "--reset"]
            assert review.main(argv) == 0
            count[stage] = 0
            continue
        ids = rng.choice([[], ["High 1"], ["Medium 1"], ["Critical 1"]])
        outcome = rng.choice(["ok", "ok", "ok", "broken"])

        def invoke(*_, ids=ids, outcome=outcome):
            if outcome == "broken":
                raise ValueError("broken")
            return report(ids), "fake"

        monkeypatch.setattr(review, "_invoke", invoke)
        if stage in started and rng.random() < 0.5:
            argv = ["recheck", NAME, "--stage", stage]
        else:
            argv = [stage, NAME]
        code = review.main(argv)
        if count[stage] >= 3 or outcome == "broken":
            assert code == 1, (seed, step)
            continue
        started.add(stage)
        held = bool(ids) and ids[0].startswith(("Critical", "High"))
        assert code == (2 if held else 0), (seed, step)
        count[stage] = count[stage] + 1 if held else 0


@pytest.mark.parametrize("seed", range(5))
def test_issue_log_accounts_for_every_id(review, monkeypatch, seed):
    rng = random.Random(seed)
    assert review.main(["register", NAME, "--by", "codex"]) == 0
    pool = [f"{t} {n}" for t in ("High", "Medium", "Low") for n in (1, 2, 11)]
    rounds = []
    for _ in range(6):
        assert (
            review.main(["history", NAME, "--stage", "pre-run", "--reset"])
            == 0
        )
        ids = [i for i in pool if rng.random() < 0.35]
        monkeypatch.setattr(
            review, "_invoke", lambda *_, ids=ids: (report(ids), "fake")
        )
        mode = (
            ["recheck", NAME, "--stage", "pre-run"]
            if rounds
            else ["pre-run", NAME]
        )
        assert review.main(mode) in (0, 2)
        rounds.append(set(ids))
    text = (RECORDS / "issues.md").read_text(encoding="utf8")
    rows = [
        [c.strip() for c in line.strip("|").split("|")]
        for line in text.splitlines()
        if line.startswith("| ")
    ]
    by_round = [r for r in rows if r[0].isdigit()]
    assert len(by_round) == len(rounds)
    before = set()
    for row, now in zip(by_round, rounds, strict=True):
        cells = [set(re.findall(r"\w+ \d+", c)) for c in row[3:]]
        assert cells == [now - before, now & before, before - now]
        before = now
    issues = {r[0]: r for r in rows if r[0].split()[0] in TIERS}
    assert set(issues) == set().union(*rounds)
    for key, row in issues.items():
        listed = [str(n) for n, ids in enumerate(rounds, 1) if key in ids]
        assert row[2].split(", ") == listed
        assert row[3] == ("Listed" if key in rounds[-1] else "Not listed")
