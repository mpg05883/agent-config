import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parents[1] / "scripts" / "build_cheatsheet.py"
)


class BuildCheatsheetTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.skills = Path(temp.name) / "skills"
        self.skills.mkdir()
        self.output = Path(temp.name) / "sheet.html"

    def add(self, name, text):
        (self.skills / name).mkdir()
        (self.skills / name / "SKILL.md").write_text(text, encoding="utf-8")

    def build(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), str(self.skills), str(self.output)],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(result.stdout + result.stderr, "")
        return self.output.read_text(encoding="utf-8")

    def test_known_locked_skill_uses_hand_written_summary(self):
        self.add(
            "deslop",
            "---\nname: deslop\ndisable-model-invocation: true\n---\n"
            "Body <b>\n",
        )
        page = self.build()
        self.assertIn("Before a PR", page)
        self.assertIn("1 skills: 1 only you can invoke, 0 that agents", page)
        self.assertIn("<pre>Body &lt;b&gt;</pre>", page)
        self.assertNotIn("Uncategorized", page)

    def test_only_a_skill_that_git_tracks_links_to_github(self):
        self.add("kept", "x\n")
        self.add("local", "x\n")
        for args in (["init", "-q"], ["add", "kept"]):
            subprocess.run(["git", "-C", str(self.skills), *args], check=True)
        repo = "https://github.com/mpg05883/agent-config/blob/main/skills"
        full = self.build()
        published = self.output.with_name("sheet-published.html")
        for page in (full, published.read_text(encoding="utf-8")):
            self.assertIn(f'href="{repo}/kept/SKILL.md"', page)
            self.assertNotIn(f"{repo}/local/", page)

    def test_rebuild_links_a_newly_tracked_skill(self):
        subprocess.run(["git", "init", "-q", str(self.skills)], check=True)
        self.add("new", "x\n")
        link = "/blob/main/skills/new/SKILL.md"
        self.assertNotIn(link, self.build())
        subprocess.run(
            ["git", "-C", str(self.skills), "add", "new"], check=True
        )
        self.assertIn(link, self.build())

    def test_published_copy_leaves_out_the_skill_text(self):
        self.add("deslop", "---\nname: deslop\n---\nSecret body\n")
        self.assertIn("Secret body", self.build())
        published = self.output.with_name("sheet-published.html")
        page = published.read_text(encoding="utf-8")
        self.assertIn("<code>/deslop</code>", page)
        self.assertIn("Before a PR", page)
        self.assertNotIn("Secret body", page)
        self.assertNotIn("expands to show", page)
        self.assertNotIn('<tr class="d"', page)

    def test_published_copy_omits_an_unsummarized_description(self):
        self.add("new", "---\nname: new\ndescription: Secret steps.\n---\nx\n")
        self.assertIn("<td>Secret steps.</td>", self.build())
        published = self.output.with_name("sheet-published.html")
        page = published.read_text(encoding="utf-8")
        self.assertIn("<code>/new</code>", page)
        self.assertNotIn("Secret steps", page)

    def test_new_skill_is_uncategorized_with_its_description(self):
        self.add(
            "plain", '---\nname: plain\ndescription: "Does a thing."\n---\nx\n'
        )
        self.add(
            "folded",
            "---\nname: folded\ndescription: >\n  First line\n  second "
            "line.\nlicense: MIT\n---\nx\n",
        )
        page = self.build()
        self.assertIn("Uncategorized", page)
        self.assertIn("<td>Does a thing.</td>", page)
        self.assertIn("<td>First line second line.</td>", page)
        self.assertIn("2 skills: 0 only you can invoke, 2 that agents", page)

    def test_category_field_files_a_new_skill_under_that_heading(self):
        self.add(
            "sorted-in",
            '---\nname: sorted-in\ndescription: "Does a thing."\ncategory: '
            "Build\n---\nx\n",
        )
        self.add(
            "quoted",
            '---\nname: quoted\ndescription: "Other."\ncategory: '
            '"Finish"\n---\nx\n',
        )
        page = self.build()
        self.assertIn('<th colspan="4">Build</th>', page)
        self.assertIn('<th colspan="4">Finish</th>', page)
        self.assertNotIn("Uncategorized", page)
        self.assertLess(page.index("Build</th>"), page.index("/sorted-in"))
        self.assertIn("<td>Does a thing.</td>", page)

    def test_unknown_category_gets_its_own_heading_before_uncategorized(self):
        self.add("odd", "---\nname: odd\ncategory: Typo Heading\n---\nx\n")
        self.add("plain", "---\nname: plain\n---\nx\n")
        page = self.build()
        self.assertLess(
            page.index("Typo Heading</th>"), page.index("Uncategorized</th>")
        )

    def test_category_uncategorized_keeps_the_skill_visible(self):
        self.add("odd", "---\nname: odd\ncategory: Uncategorized\n---\nx\n")
        page = self.build()
        self.assertIn("/odd", page)
        self.assertIn("Uncategorized</th>", page)

    def test_blank_commented_or_indented_category_is_handled(self):
        self.add("blank", "---\nname: blank\ncategory:   \n---\nx\n")
        self.add(
            "commented",
            "---\nname: commented\ncategory: Build # note\n---\nx\n",
        )
        self.add(
            "nested",
            "---\nname: nested\nmetadata:\n  category: Finish\n---\nx\n",
        )
        page = self.build()
        self.assertIn('<th colspan="4">Build</th>', page)  # comment stripped
        self.assertNotIn(
            '<th colspan="4">Finish</th>', page
        )  # indented key ignored
        self.assertNotIn(
            '<th colspan="4"> </th>', page
        )  # blank is not a heading
        self.assertIn("Uncategorized</th>", page)  # blank + nested fall here

    def test_category_heading_is_html_escaped(self):
        self.add("odd", "---\nname: odd\ncategory: Build & <b>Test\n---\nx\n")
        page = self.build()
        self.assertIn("Build &amp; &lt;b&gt;Test</th>", page)

    def test_summaries_entry_wins_over_category_field(self):
        self.add("deslop", "---\nname: deslop\ncategory: Build\n---\nx\n")
        page = self.build()
        self.assertIn("Before a PR", page)
        self.assertNotIn('<th colspan="4">Build</th>', page)

    def test_rebuild_picks_up_added_skill_and_skips_folder_without_skill_file(
        self,
    ):
        (self.skills / "synced").mkdir()
        self.add("first", "no front matter\n")
        self.assertIn("1 skills", self.build())
        self.add("second", "---\nname: second\n---\nx\n")
        page = self.build()
        self.assertIn("2 skills", page)
        self.assertNotIn("/synced", page)
        self.assertEqual(list(self.output.parent.glob("*.tmp")), [])


if __name__ == "__main__":
    unittest.main()
