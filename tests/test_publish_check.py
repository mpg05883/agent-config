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
        self.sheet = self.root / "docs" / "skill-cheat-sheet.html"
        self.sheet.write_text("one", encoding="utf-8")

    def run_hook(self, *args, entrypoint="cli", **payload):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--agents-dir", str(self.root)]
            + list(args),
            input=json.dumps({"session_id": "first", **payload}),
            env={**os.environ, "CLAUDE_CODE_ENTRYPOINT": entrypoint},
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
        self.assertIn("skill-cheat-sheet.html", answer["reason"])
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


if __name__ == "__main__":
    unittest.main()
