"""Randomized property tests for the verify-fix-loop re-check helpers.

The workflow scripts use top-level await and injected globals, so the helpers
are cut out of the source instead of importing the modules.
"""

import ast
import json
import random
import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPTS = (
    Path(__file__).resolve().parents[1] / "skills/verify-fix-loop/scripts"
)
SEVERITIES = ["Critical", "High", "Medium", "Low"]
SERIOUS = ("Critical", "High")
# The rule each verifier must still see when it runs again after a fix.
RECHECK_RULES = {
    "code-review": "You are read-only.",
    "blast-radius": "Edit no repo files.",
    "property-based-testing": "Add no dependencies.",
    "interrogate": "Report only findings reproduced by a failing command",
}
needs_node = pytest.mark.skipif(
    not shutil.which("node"), reason="node not installed"
)


def load_py(*names):
    tree = ast.parse((SCRIPTS / "verify_fix_loop.py").read_text("utf-8"))
    tree.body = [
        n
        for n in tree.body
        if isinstance(n, ast.FunctionDef) and n.name in names
    ]
    namespace = {"json": json, "SKILLS_DIR": Path("skills")}
    exec(compile(tree, "verify_fix_loop.py", "exec"), namespace)
    return namespace


def load_prompt_builder():
    return load_py(
        "build_verifier_prompt",
        "build_recheck_task",
        "compact_json",
        "skill_path",
    )["build_verifier_prompt"]


def cut_js(start, end):
    source = (SCRIPTS / "verify_fix_loop.js").read_text("utf-8")
    first = source.index(start)
    return source[first : source.index(end, first)]


def run_node(script, payload):
    proc = subprocess.run(
        ["node", "-e", script],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return json.loads(proc.stdout)


def random_result(rng, tag):
    result = {
        "passed": rng.random() < 0.5,
        "summary": tag,
        "findings": [
            {"severity": rng.choice(SEVERITIES), "title": f"{tag}-{i} é`$"}
            for i in range(rng.randrange(6))
        ],
    }
    if rng.random() < 0.7:
        result["proposed_tests"] = [
            {"path": f"tests/{tag}_{i}.py", "content": "x", "summary": ""}
            for i in range(rng.randrange(3))
        ]
    return result


def random_pairs(count=500):
    rng = random.Random(0)
    return [
        (random_result(rng, "before"), random_result(rng, "after"))
        for _ in range(count)
    ]


def test_merge_recheck_invariants():
    merge = load_py("merge_recheck")["merge_recheck"]
    for before, after in random_pairs():
        snapshot = json.dumps([before, after])
        merged = merge(before, after)
        kept = [f for f in before["findings"] if f["severity"] not in SERIOUS]
        assert merged["findings"] == kept + after["findings"]
        assert merged["passed"] == after["passed"]
        assert merged["summary"] == after["summary"]
        expected = after.get("proposed_tests") or before.get(
            "proposed_tests", []
        )
        assert all(t in merged["proposed_tests"] for t in expected)
        assert json.dumps([before, after]) == snapshot


def test_recheck_prompt_carries_every_finding_and_the_fix_diff():
    build = load_prompt_builder()
    for before, _ in random_pairs(100):
        findings = before["findings"]
        prompt = build(
            "code-review",
            "base",
            "spec",
            {"commands": []},
            ("abc123", findings),
        )
        assert "git diff abc123" in prompt
        assert "git diff base..HEAD" in prompt
        body = prompt.split("Findings to re-check:\n", 1)[1]
        assert json.JSONDecoder().raw_decode(body)[0] == findings


@pytest.mark.parametrize("name", RECHECK_RULES)
def test_recheck_prompt_keeps_verifier_rules(name):
    prompt = load_prompt_builder()(
        name, "base", "spec", {"commands": []}, ("abc123", [])
    )
    assert RECHECK_RULES[name] in prompt
    assert f"{name}/SKILL.md" in prompt


@needs_node
def test_js_recheck_prompt_keeps_verifier_rules():
    script = (
        "const where = '', spec = '', commit1 = 'abc123'\n"
        "const pre = { base_sha: 'base' }\n"
        "const skillFile = name => `skills/${name}/SKILL.md`\n"
        + cut_js("function reviewPrompt", "const isSerious")
        + "const names = JSON.parse(require('fs').readFileSync(0, 'utf8'))\n"
        "console.log(JSON.stringify(names.map(\n"
        "  n => reviewPrompt(n, { commands: [] }, []))))\n"
    )
    prompts = run_node(script, list(RECHECK_RULES))
    for (name, rule), prompt in zip(
        RECHECK_RULES.items(), prompts, strict=False
    ):
        assert rule in prompt
        assert f"{name}/SKILL.md" in prompt


@needs_node
def test_js_merge_matches_python():
    merge = load_py("merge_recheck")["merge_recheck"]
    pairs = random_pairs()
    script = cut_js("const isSerious", "const results = {}") + (
        "const pairs = JSON.parse(require('fs').readFileSync(0, 'utf8'))\n"
        "console.log(JSON.stringify(pairs.map(p => mergeRecheck(...p))))\n"
    )
    for (before, after), got in zip(
        pairs, run_node(script, pairs), strict=False
    ):
        want = merge(before, after)
        # JSON.stringify drops an undefined proposed_tests.
        got.setdefault("proposed_tests", [])
        assert got == want


@needs_node
def test_js_unexplained_failure_is_rerun_in_full():
    body = cut_js("const isSerious", "const allFindings")
    script = (
        "const prompts = [], REVIEW = {}\n"
        "const reviewPrompt = (name, baseline, recheck) => recheck\n"
        "const agent = async p => (prompts.push(p ?? null), null)\n"
        "const parallel = t => Promise.all(t.map(f => f()))\n"
        + body
        + "results.a = { passed: false, findings: [] }\n"
        "results.b = { passed: false, findings: [{ severity: 'High' }] }\n"
        "const problems = [{ verifier: 'a' }, { verifier: 'b' }]\n"
        "verify(['a', 'b'], {}, 1, problems).then(\n"
        "  () => console.log(JSON.stringify(prompts)))\n"
    )
    assert run_node(script, None) == [None, [{"verifier": "b"}]]


def test_has_serious_finding():
    check = load_py("has_serious_finding")["has_serious_finding"]
    assert not check({"findings": []})
    assert not check({"findings": [{"severity": "Low"}]})
    assert check({"findings": [{"severity": "High"}]})
