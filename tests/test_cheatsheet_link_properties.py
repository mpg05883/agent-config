"""Randomized properties of the GitHub links on both cheat sheets."""

import html
import random
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_cheatsheet  # noqa: E402
import build_hooks_page  # noqa: E402

REPO = "https://github.com/mpg05883/agent-config/blob/main"
# Names that need HTML escaping or look like a template placeholder. None
# needs percent-encoding beyond what a browser does itself.
NAMES = (
    "deslop",
    "grilling",
    "tdd",
    "a&b",
    "it's",
    "x y",
    "\u00e9t\u00e9",
    "@BODY@",
    "a.b",
    "-dash",
    "new-skill",
)


def read_links(page):
    return [html.unescape(u) for u in re.findall(r'<a href="([^"]*)"', page)]


class SkillLinkPropertiesTest(unittest.TestCase):
    def test_links_are_exactly_the_tracked_skills(self):
        for seed in range(12):
            rng = random.Random(seed)
            with tempfile.TemporaryDirectory() as temp:
                self.check_history(Path(temp) / "skills", rng, seed)

    def check_history(self, skills, rng, seed):
        skills.mkdir()

        def git(*args):
            subprocess.run(["git", "-C", str(skills), *args], check=True)

        git("init", "-q")
        present, tracked = set(), set()
        for step in range(10):
            name = rng.choice(NAMES)
            path = f"./{name}/SKILL.md"
            op = rng.choice(["add", "add", "track", "track", "untrack", "rm"])
            if op == "add":
                (skills / name).mkdir(exist_ok=True)
                (skills / name / "SKILL.md").write_text(
                    f"---\nname: {name}\ndescription: SECRETDESC\n---\n"
                    "SECRETBODY\n",
                    encoding="utf-8",
                )
                present.add(name)
            elif op == "track" and name in present:
                git("add", "--", path)
                tracked.add(name)
            elif op == "untrack" and name in tracked:
                git("rm", "-q", "--cached", "-f", "--", path)
                tracked.discard(name)
            elif op == "rm" and name in present:
                shutil.rmtree(skills / name)
                present.discard(name)
            expected = sorted(
                f"{REPO}/skills/{n}/SKILL.md" for n in present & tracked
            )
            for full in (True, False):
                page = build_cheatsheet.build(skills, full)
                where = f"seed {seed} step {step} full {full}"
                self.assertEqual(sorted(read_links(page)), expected, where)
                self.assertEqual(page.count("</a>"), len(expected), where)
                if not full:
                    self.assertNotIn("SECRET", page, where)

    def test_a_folder_outside_git_gets_no_links(self):
        with tempfile.TemporaryDirectory() as temp:
            skills = Path(temp)
            (skills / "tdd").mkdir()
            (skills / "tdd" / "SKILL.md").write_text("x\n", encoding="utf-8")
            self.assertEqual(read_links(build_cheatsheet.build(skills)), [])


class HookLinkPropertiesTest(unittest.TestCase):
    def test_links_point_at_exactly_the_scripts_that_exist(self):
        scripts = list(build_hooks_page.collect_hooks(ROOT))
        for seed in range(60):
            rng = random.Random(seed)
            with tempfile.TemporaryDirectory() as temp:
                agents = Path(temp)
                chosen = {}
                for script in scripts:
                    folder = rng.choice(["hooks", "scripts", None])
                    if folder:
                        (agents / folder).mkdir(exist_ok=True)
                        (agents / folder / script).write_text(
                            '"""Doc <a href="x">."""\n', encoding="utf-8"
                        )
                        chosen[script] = f"{REPO}/{folder}/{script}"
                page = build_hooks_page.build(agents)
                # Once in the table and once in the details heading.
                self.assertEqual(
                    sorted(read_links(page)),
                    sorted(list(chosen.values()) * 2),
                    f"seed {seed}",
                )

    def test_every_link_of_this_repo_names_a_tracked_file(self):
        listed = subprocess.run(
            ["git", "-C", str(ROOT), "ls-files", "-z"],
            capture_output=True,
            encoding="utf-8",
            check=True,
        ).stdout.split("\0")
        pages = (
            build_hooks_page.build(ROOT),
            build_cheatsheet.build(ROOT / "skills", False),
        )
        for page in pages:
            links = read_links(page)
            self.assertTrue(links)
            for link in links:
                self.assertIn(link.removeprefix(f"{REPO}/"), listed)


if __name__ == "__main__":
    unittest.main()
