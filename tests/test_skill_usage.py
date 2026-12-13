import importlib.util
import json
import os
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "skill_usage.py"
spec = importlib.util.spec_from_file_location("skill_usage", SCRIPT)
skill_usage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(skill_usage)


class SuggestTest(unittest.TestCase):
    def test_unused_unreferenced_skill_is_delete_candidate(self):
        self.assertEqual(
            skill_usage.suggest("REMOVE?", True, 0, 30)[0], "DELETE"
        )

    def test_unused_referenced_agent_invocable_skill_is_disable_candidate(
        self,
    ):
        self.assertEqual(
            skill_usage.suggest("CHECK", False, 0, 30)[0], "DISABLE"
        )
        # Already user-only: nothing more to disable.
        self.assertIsNone(skill_usage.suggest("CHECK", True, 0, 30))

    def test_heavily_used_user_only_skill_is_promote_candidate(self):
        # 5/week over 28 days is 20 uses.
        self.assertEqual(
            skill_usage.suggest("KEEP", True, 20, 28)[0], "PROMOTE"
        )
        self.assertIsNone(skill_usage.suggest("KEEP", True, 19, 28))
        # Agent-invocable skills never need promoting.
        self.assertIsNone(skill_usage.suggest("KEEP", False, 50, 28))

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


class AntigravityUsageTest(unittest.TestCase):
    def _write_transcript(
        self, brain, conv_id, records, filename="transcript.jsonl"
    ):
        log_dir = brain / conv_id / ".system_generated" / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        path = log_dir / filename
        path.write_text(
            "\n".join(json.dumps(r) for r in records) + "\n",
            encoding="utf-8",
        )
        return path

    def test_counts_slash_command_and_read_file_deduped_per_session(self):
        with tempfile.TemporaryDirectory() as temp:
            brain = Path(temp)
            self._write_transcript(
                brain,
                "conv-1",
                [
                    {
                        "type": "USER_INPUT",
                        "content": (
                            "<ADDITIONAL_METADATA>\n"
                            "/deslop is a [Slash Command]:\n"
                            "<SKILL>The user requested you read and use the "
                            '"deslop" skill. The path to the skill file is:\n'
                            r"C:\Users\Mike\.agents\skills\deslop\SKILL.md"
                            "</SKILL>\n</ADDITIONAL_METADATA>"
                        ),
                    },
                    {
                        "type": "PLANNER_RESPONSE",
                        "tool_calls": [
                            {
                                "name": "read_file",
                                "args": {
                                    "Path": (
                                        r'"C:\\Users\\Mike\\.agents\\skills'
                                        r'\\deslop\\SKILL.md"'
                                    )
                                },
                            },
                            {
                                "name": "view_file",
                                "args": {
                                    "AbsolutePath": (
                                        r"C:\Users\Mike\.gemini\config\skills"
                                        r"\gh-pr\SKILL.md"
                                    )
                                },
                            },
                        ],
                    },
                ],
            )
            counts = skill_usage.antigravity_usage(
                ["deslop", "gh-pr", "unused"], brain, since=0
            )
            self.assertEqual(counts, {"deslop": 1, "gh-pr": 1, "unused": 0})

    def test_ignores_builtins_plugins_non_reads_and_plain_mentions(self):
        with tempfile.TemporaryDirectory() as temp:
            brain = Path(temp)
            self._write_transcript(
                brain,
                "conv-1",
                [
                    {
                        "type": "USER_INPUT",
                        "content": (
                            r"please delete C:\Users\Mike\.agents\skills"
                            r"\deslop\SKILL.md"
                        ),
                    },
                    {
                        "type": "PLANNER_RESPONSE",
                        "tool_calls": [
                            {
                                "name": "read_file",
                                "args": {
                                    "Path": (
                                        r"C:\Users\Mike\.gemini\antigravity"
                                        r"\builtin\skills\deslop\SKILL.md"
                                    )
                                },
                            },
                            {
                                "name": "read_file",
                                "args": {
                                    "Path": (
                                        r"C:\Users\Mike\.gemini\config\plugins"
                                        r"\foo\skills\deslop\SKILL.md"
                                    )
                                },
                            },
                            {
                                "name": "edit_file",
                                "args": {
                                    "Path": (
                                        r"C:\Users\Mike\.agents\skills"
                                        r"\deslop\SKILL.md"
                                    )
                                },
                            },
                        ],
                    },
                ],
            )
            # transcript_full.jsonl must never be counted.
            self._write_transcript(
                brain,
                "conv-2",
                [
                    {
                        "type": "PLANNER_RESPONSE",
                        "tool_calls": [
                            {
                                "name": "read_file",
                                "args": {
                                    "Path": (
                                        r"C:\Users\Mike\.agents\skills"
                                        r"\deslop\SKILL.md"
                                    )
                                },
                            }
                        ],
                    }
                ],
                filename="transcript_full.jsonl",
            )
            counts = skill_usage.antigravity_usage(["deslop"], brain, since=0)
            self.assertEqual(counts, {"deslop": 0})

    def test_respects_since_window_and_missing_dir(self):
        with tempfile.TemporaryDirectory() as temp:
            brain = Path(temp)
            old = self._write_transcript(
                brain,
                "conv-old",
                [
                    {
                        "type": "PLANNER_RESPONSE",
                        "tool_calls": [
                            {
                                "name": "read_file",
                                "args": {
                                    "Path": (
                                        r"/home/u/.agents/skills/deslop/"
                                        r"SKILL.md"
                                    )
                                },
                            }
                        ],
                    }
                ],
            )
            old_time = time.time() - 60 * 86400
            os.utime(old, (old_time, old_time))
            since = time.time() - 30 * 86400
            self.assertEqual(
                skill_usage.antigravity_usage(["deslop"], brain, since=since),
                {"deslop": 0},
            )
            self.assertEqual(
                skill_usage.antigravity_usage(
                    ["deslop"], brain / "missing", since=0
                ),
                {"deslop": 0},
            )


if __name__ == "__main__":
    unittest.main()
