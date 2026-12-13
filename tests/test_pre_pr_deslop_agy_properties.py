"""Randomized property tests for the hook's Antigravity payload path."""

import importlib.util
import io
import json
import random
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

spec = importlib.util.spec_from_file_location(
    "pre_pr_deslop", ROOT / "hooks" / "pre_pr_deslop.py"
)
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)

FRAGMENTS = (
    "gh pr create",
    "gh.exe pr create",
    "python gh_pr.py create",
    '"C:\\Program Files\\py\\python.exe" gh_pr.py create',
    "git push",
    "echo",
    " ",
    " && ",
    "; ",
    "\n",
    "\t",
    "|",
    '"',
    "'",
    "\\",
    "<>&",
    "é \u2028 😀",
    "\x00",
)


def build_text(rng):
    return "".join(rng.choice(FRAGMENTS) for _ in range(rng.randrange(8)))


@pytest.fixture
def run_agy(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(hook.tempfile, "gettempdir", lambda: str(tmp_path))

    def run(session, name, args):
        payload = {
            "conversationId": session,
            "cwd": "c",
            "toolCall": {"name": name, "args": args},
        }
        monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(payload)))
        assert hook.main() == 0
        return capsys.readouterr().out

    return run


def test_decode_inverts_json_quoting():
    rng = random.Random(0)
    for _ in range(5000):
        text = build_text(rng)
        for ensure_ascii in (True, False):
            quoted = json.dumps(text, ensure_ascii=ensure_ascii)
            assert hook.decode_quoted(quoted) == text, repr(text)


def test_shell_text_is_never_rewritten_unless_wholly_quoted():
    rng = random.Random(1)
    for _ in range(5000):
        text = build_text(rng)
        decoded = hook.decode_quoted(text)
        if decoded != text:
            assert text.startswith('"') and text.rstrip().endswith('"'), text


def test_only_decision_is_one_deny_and_quoting_does_not_matter(run_agy):
    rng = random.Random(2)
    for index in range(600):
        text = build_text(rng)
        if text.startswith('"'):
            text = "git push; " + text
        expected = hook.is_pr_create_command(text)
        name = rng.choice(("run_command", "call_mcp_tool", "other"))
        for form, command in enumerate((text, json.dumps(text))):
            session = f"{index}-{form}"
            first = run_agy(session, name, {"CommandLine": command})
            second = run_agy(session, name, {"CommandLine": command})
            if expected:
                assert json.loads(first)["decision"] == "deny", repr(command)
            else:
                assert first == "", repr(command)
            assert second == "", repr(command)
