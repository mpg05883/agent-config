import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "hooks" / "publish_check.py"


class PublishCheckTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        (self.root / "docs").mkdir()
        self.sheet = self.root / "docs" / "skill-cheat-sheet-published.html"
        self.sheet.write_text("one", encoding="utf-8")
        # Only a clone that has published before is asked.
        self.state = self.root / ".git" / "agent-publish.json"
        self.run_hook("--mark", "skills", "older")

    def test_clone_that_never_published_is_not_asked(self):
        self.state.unlink()
        self.assertIsNone(self.run_hook())

    def run_hook(self, *args, entrypoint="cli", attended="1", **payload):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--agents-dir", str(self.root)]
            + list(args),
            input=json.dumps({"session_id": "first", **payload}),
            env={
                **os.environ,
                "CLAUDE_CODE_ENTRYPOINT": entrypoint,
                "CLAUDE_CODE_SESSION_ATTENDED": attended,
            },
            capture_output=True,
            text=True,
            check=True,
        )
        return json.loads(result.stdout) if result.stdout else None

    def read_mark(self, reason):
        return reason.split("--mark ")[1].split()[:2]

    def test_asks_once_per_session_until_marked(self):
        answer = self.run_hook()
        self.assertEqual(answer["decision"], "block")
        self.assertIn("skill-cheat-sheet-published.html", answer["reason"])
        self.assertNotIn("hooks.html", answer["reason"])
        self.assertIsNone(self.run_hook())
        self.assertIsNotNone(self.run_hook(session_id="second"))

    def test_marked_page_is_quiet_until_it_changes(self):
        mark = self.read_mark(self.run_hook()["reason"])
        self.run_hook("--mark", *mark)
        self.assertIsNone(self.run_hook(session_id="second"))
        self.sheet.write_text("two", encoding="utf-8")
        self.assertIsNotNone(self.run_hook(session_id="second"))

    def test_stays_quiet_when_it_must_not_block(self):
        self.assertIsNone(self.run_hook(stop_hook_active=True))
        self.assertIsNone(self.run_hook(entrypoint="sdk-cli"))
        # A nested `claude -p` keeps its parent's entrypoint.
        self.assertIsNone(
            self.run_hook(entrypoint="claude-desktop", attended="0")
        )

    def test_alternating_sessions_are_each_asked_once(self):
        asked = [
            self.run_hook(session_id=session) is not None
            for session in ("a", "b", "a", "b")
        ]
        self.assertEqual(asked, [True, True, False, False])

    def test_reverted_version_is_not_asked_again(self):
        asked = []
        for text in ("one", "two", "one", "two"):
            self.sheet.write_text(text, encoding="utf-8")
            asked.append(self.run_hook() is not None)
        self.assertEqual(asked, [True, True, False, False])

    def test_printed_mark_command_runs_in_this_shell(self):
        reason = self.run_hook()["reason"]
        command = reason.split("Then: ")[1].splitlines()[0]
        command = command.replace(SCRIPT.parents[1].as_posix(), "unused")
        script = (self.root / "hooks" / "publish_check.py").as_posix()
        command = command.replace(script, SCRIPT.as_posix())
        subprocess.run(
            f'{command} --agents-dir "{self.root}"', shell=True, check=True
        )
        self.assertIsNone(self.run_hook(session_id="second"))


if __name__ == "__main__":
    unittest.main()
