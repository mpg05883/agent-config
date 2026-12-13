import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parents[1] / "scripts" / "build_hooks_page.py"
)


class BuildHooksPageTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.output = Path(temp.name) / "hooks.html"

    def build(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), str(self.output)],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(result.stdout + result.stderr, "")
        return self.output.read_text(encoding="utf-8")

    def test_lists_each_hook_with_its_events_and_agents(self):
        page = self.build()
        self.assertIn(
            "<code>pre_shell.py</code></td><td>Before a tool call</td>"
            "<td>Claude Code, Antigravity, Codex</td>",
            page,
        )
        self.assertIn(
            "<code>publish_check.py</code></td><td>Agent stops</td>"
            "<td>Claude Code</td>",
            page,
        )
        self.assertIn("<h2>done_check.py</h2>", page)
        self.assertIn("uv run pytest -q", page)
        self.assertIn('name="claude:search"', page)

    def test_building_twice_gives_the_same_page(self):
        self.assertEqual(self.build(), self.build())


if __name__ == "__main__":
    unittest.main()
