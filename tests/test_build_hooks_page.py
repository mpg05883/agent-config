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
            "<code>pre_shell.py</code></a></td><td>Before a tool call</td>"
            "<td>Claude Code, Antigravity, Codex</td>",
            page,
        )
        self.assertIn(
            "<code>publish_check.py</code></a></td><td>Agent stops</td>"
            "<td>Claude Code</td>",
            page,
        )
        repo = "https://github.com/mpg05883/agent-config/blob/main"
        for path in ("hooks/done_check.py", "scripts/build_hooks_page.py"):
            self.assertIn(f'href="{repo}/{path}"', page)
        self.assertIn("uv run pytest -q", page)
        self.assertIn('name="claude:search"', page)

    def test_every_registered_hook_has_a_link(self):
        page = self.build()
        rows = page.count("<tr><td>")
        self.assertGreater(rows, 0)
        self.assertEqual(page.count('<tr><td><a href="https://'), rows)

    def test_building_twice_gives_the_same_page(self):
        self.assertEqual(self.build(), self.build())


if __name__ == "__main__":
    unittest.main()
