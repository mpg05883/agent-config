import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "skill_usage.py"
spec = importlib.util.spec_from_file_location("skill_usage", SCRIPT)
skill_usage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(skill_usage)


class SuggestTest(unittest.TestCase):
    def test_unused_unreferenced_skill_is_delete_candidate(self):
        self.assertEqual(
            skill_usage.suggest("a", "REMOVE?", True, 0, 30)[0], "DELETE"
        )

    def test_unused_referenced_agent_invocable_skill_is_disable_candidate(self):
        self.assertEqual(
            skill_usage.suggest("a", "CHECK", False, 0, 30)[0], "DISABLE"
        )
        # Already user-only: nothing more to disable.
        self.assertIsNone(skill_usage.suggest("a", "CHECK", True, 0, 30))

    def test_heavily_used_user_only_skill_is_promote_candidate(self):
        # 5/week over 28 days is 20 uses.
        self.assertEqual(
            skill_usage.suggest("a", "KEEP", True, 20, 28)[0], "PROMOTE"
        )
        self.assertIsNone(skill_usage.suggest("a", "KEEP", True, 19, 28))
        # Agent-invocable skills never need promoting.
        self.assertIsNone(skill_usage.suggest("a", "KEEP", False, 50, 28))

    def test_is_user_only_reads_frontmatter_without_writing(self):
        with tempfile.TemporaryDirectory() as temp:
            skill = Path(temp)
            file = skill / "SKILL.md"
            text = "---\nname: x\ndisable-model-invocation: true\n---\nBody\n"
            file.write_text(text, encoding="utf-8")
            self.assertTrue(skill_usage.is_user_only(skill))
            self.assertEqual(file.read_text(encoding="utf-8"), text)
            file.write_text("---\nname: x\n---\nBody\n", encoding="utf-8")
            self.assertFalse(skill_usage.is_user_only(skill))


if __name__ == "__main__":
    unittest.main()
