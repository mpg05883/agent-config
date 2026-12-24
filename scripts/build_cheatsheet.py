#!/usr/bin/env python3
"""Build docs/skill-cheat-sheet.html from the skills in ~/.agents/skills.

Run by a Claude Code SessionStart hook that setup.sh registers. Takes optional
`SKILLS_DIR OUTPUT` arguments. It also writes `OUTPUT` with `-published` added
to its name: the same table without the text of each skill, which is the copy
that gets published. Prints nothing, because SessionStart output
enters the context. A skill missing from SUMMARIES is listed under the
heading named by its `category:` front matter field, or under "Uncategorized"
if it has none, with its own description. A SUMMARIES entry wins over
`category:`.
"""

import html
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

REPO_URL = "https://github.com/mpg05883/agent-config/blob/main"

# group -> skill -> (use it when, what it does)
SUMMARIES = {
    "Plan and design": {
        "grilling": (
            "You want a plan or design stress-tested",
            "Interviews you in rounds, with a recommended answer each",
        ),
        "codebase-design": (
            "You're about to design or refactor a module",
            "Sketches testable interfaces before code",
        ),
        "design-experiment": (
            "You're planning an experiment, ablation or EDA",
            "Drafts a writeup for approval, then scaffolds it",
        ),
        "hparam-tuning": (
            "You're about to tune, or training is unstable",
            "Gives a tuning playbook",
        ),
        "in-your-own-words": (
            "You want to check the agent understood your goal",
            "Restates your goals and the problem",
        ),
        "give-me-prompt": (
            "You want a prompt to paste elsewhere",
            "Drafts the prompt without running the task",
        ),
    },
    "Build": {
        "using-git-worktrees": (
            "Starting a feature or refactor",
            "Sets up an isolated workspace",
        ),
        "tdd": (
            "Writing deterministic code (transforms, losses, metrics)",
            "Writes the failing test first",
        ),
        "ponytail": (
            "Changes or replies are getting bloated",
            "Makes the smallest complete change",
        ),
        "chore": (
            "A small mechanical change",
            "Branches, opens a PR, enables squash auto-merge",
        ),
        "give-me-command": (
            "You want to run something yourself",
            "Gives copy-paste bash commands without running them",
        ),
    },
    "Debug and review": {
        "systematic-debugging": (
            "Any bug or test failure",
            "Finds the root cause before fixing",
        ),
        "code-review": (
            "A non-trivial change is written",
            "Reviews it against standards and spec",
        ),
        "interrogate": (
            "You want a change or design attacked",
            "Keeps only findings a command reproduces",
        ),
        "blast-radius": (
            "A change could break things elsewhere",
            "Checks configs, shapes and callers",
        ),
        "verify-fix-loop": (
            "After a non-trivial change is committed",
            "Runs independent verifiers and fixes serious findings",
        ),
        "property-based-testing": (
            "Tests should cover many inputs, not a few examples",
            "Writes, reviews and debugs property tests",
        ),
        "deslop": ("Before a PR", "Removes AI code clutter"),
    },
    "Finish": {
        "verification-before-completion": (
            'Before saying "done" or committing',
            "Requires fresh passing output",
        ),
        "create-verification-skill": (
            "A repo has no scripted way to prove its behavior",
            "Writes a project skill that runs the app and captures proof",
        ),
        "maintain-verification-skill": (
            "A project's verification skill may have drifted",
            "Re-drives every mapped feature and proposes proven fixes",
        ),
        "finishing-a-development-branch": (
            "Tests pass",
            "Merges, opens a PR or keeps the branch, and cleans up safely",
        ),
        "pr-ci-loop": (
            "A committed branch needs a PR and green CI",
            "Opens a draft PR and fixes failing checks, without merging",
        ),
    },
    "Understand and catch up": {
        "clarify": (
            '"What does X mean?"',
            "Explains one term or snippet plainly",
        ),
        "recall": ('"Where did I leave off?"', "Writes a status brief"),
        "handoff": (
            "Another agent or session will continue the work",
            "Saves a handoff doc and gives you the next prompt",
        ),
        "backlog": (
            "You want to save or triage follow-ups",
            "Manages the backlog in Linear",
        ),
        "graphify": (
            "You ask how a codebase or project fits together",
            "Builds a knowledge graph and answers from it",
        ),
        "watch-video": (
            "You want what a video says or shows",
            "Gets the transcript, or also reads the frames",
        ),
    },
    "Annotate and visualize": {
        "plannotator": (
            "A Plannotator task not covered below",
            "Reference for the tool",
        ),
        "diagram": (
            "You need an editable diagram",
            "Renders .diagram.json to SVG",
        ),
        "diagram-design": (
            "You want a polished diagram or chart",
            "Builds it, or converts a draw.io or Mermaid file",
        ),
        "visualise": (
            "An inline visual beats plain text",
            "Shows an SVG or HTML widget in chat",
        ),
        "archify": (
            "You want an architecture or flow diagram",
            "Creates validated, explorable diagrams",
        ),
        "answer-me-with-html": (
            "A visual page would beat plain text",
            "Builds a one-page HTML explainer",
        ),
    },
    "Agent setup": {
        "correct": (
            "Agents keep repeating a mistake",
            "Adds checks that prevent it",
        ),
        "mistake": (
            "An agent got something wrong or did something you disliked",
            "Logs it to the cross-repo mistake log",
        ),
        "claude-md-improver": (
            "Instruction files are stale",
            "Audits CLAUDE.md and AGENTS.md",
        ),
        "writing-for-agents": (
            "Editing a skill or instruction file",
            "Guides the writing",
        ),
        "find-skills": (
            "You want a new capability",
            "Searches for and installs skills",
        ),
        "roundtable": (
            "You want several models' opinions",
            "Runs a 2-round debate across CLIs",
        ),
        "repo-readiness": (
            "You want to know if a repo is ready for agents",
            "Scores docs, rules, lint, hooks, tests and CI",
        ),
    },
    "Orca": {
        "orca-cli": (
            "You want Orca worktrees, terminals or another agent",
            "Drives Orca through its orca command",
        ),
        "orca-computer-use": (
            "A desktop app needs clicks or typing",
            "Operates the window in the background",
        ),
        "orca-linear": (
            "Working on a Linear ticket inside Orca",
            "Reads, updates and creates tickets",
        ),
    },
}

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" \
content="width=device-width,initial-scale=1">
<title>Skill Cheat Sheet</title>
<meta name="claude:search" content="A searchable \
cheat sheet of agent skills, grouped by stage of work. Shows when to use each \
slash command, what it does, and whether only the user can invoke it.@ABOUT@">
<style>
:root{--bg:#f7f9fb;--fg:#17212b;--muted:#586776;--line:#d5dde5;--band:#e8eef4;--accent:#0b6e8a;--on:#fff}
@media \
(prefers-color-scheme:dark){:root{--bg:#10161c;--fg:#e4ebf2;--muted:#98a8b8;--line:#2a3743;--band:#1a242e;--accent:#5cc4df;--on:#08222b;color-scheme:dark}}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.45 \
system-ui,sans-serif}
main{max-width:1000px;margin:auto;padding:24px 16px}
h1{margin:0 0 4px;font-size:24px}p{margin:0 0 16px;color:var(--muted)}
.bar{display:flex;flex-wrap:wrap;gap:16px;align-items:center;margin-bottom:12px}
input[type=search]{flex:1;min-width:200px;padding:8px \
10px;font:inherit;background:var(--bg);color:var(--fg);border:1px solid \
var(--line);border-radius:6px}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.wrap{overflow-x:auto}table{border-collapse:collapse;width:100%;min-width:620px}
th,td{text-align:left;vertical-align:top;padding:7px 10px;border-bottom:1px \
solid var(--line)}
.group th{background:var(--band)}code{font:13px \
ui-monospace,Consolas,monospace;white-space:nowrap}
a{color:var(--accent)}.gh{margin-left:6px;text-decoration:none}
.who{font-size:12px;white-space:nowrap;color:var(--muted)}
.who.you{background:var(--accent);color:var(--on);padding:2px \
7px;border-radius:99px}
[hidden]{display:none}
.t{background:none;border:0;padding:0;color:var(--accent);cursor:pointer;font:inherit;white-space:nowrap}
.t::before{content:"▸";display:inline-block;width:1.1em}.t[aria-expanded=true]::before{content:"▾"}
.d td{background:var(--band)}.d h2{margin:4px \
0;font-size:13px;color:var(--muted)}
pre{margin:0 0 10px;padding:10px;background:var(--bg);border:1px solid \
var(--line);border-radius:6px;font:12.5px/1.5 \
ui-monospace,Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere}
</style></head><body><main>
<h1>Skill Cheat Sheet</h1>
<p>Last updated: @UPDATED@</p>
<p>@TOTAL@ skills: @LOCKED@ only you can invoke, @OPEN@ that agents can use \
too.@HINT@</p>
<div class="bar"><input type="search" id="q" placeholder="Filter, e.g. bug, \
PR, plan" aria-label="Filter skills">
<label><input type="checkbox" id="mine"> Only skills I must type</label></div>
<div class="wrap"><table><thead><tr><th>Skill</th><th>Who</th><th>Use it \
when</th><th>What it does</th></tr></thead>
@BODY@</table></div><p id="none" hidden>No skill matches. Try a shorter \
word.</p>
</main><script>
const q=document.getElementById('q'),mine=document.getElementById('mine');
const isOpen=b=>b.getAttribute('aria-expanded')==='true';
function f(){const t=q.value.toLowerCase();let any=false;
for(const body of document.querySelectorAll('tbody')){let n=0;
for(const r of body.querySelectorAll('.s')){const \
ok=r.textContent.toLowerCase().includes(t)&&(!mine.checked||!!r.querySelector('.you'));
r.hidden=!ok;const d=r.nextElementSibling;
if(d&&d.className==='d')d.hidden=!ok||!isOpen(r.querySelector('.t'));if(ok)n++}
body.hidden=!n;any=any||n>0}
document.getElementById('none').hidden=any}
q.oninput=f;mine.onchange=f;
for(const b of document.querySelectorAll('.t'))b.onclick=()=>{const \
open=!isOpen(b);b.setAttribute('aria-expanded',open);
document.getElementById(b.getAttribute('aria-controls')).hidden=!open};
</script></body></html>
"""


def split_skill(text):
    """Return (front matter, content). Front matter is empty if the file has
    none."""
    match = re.match(r"---[ \t]*\n(.*?)^---[ \t]*$(.*)", text, re.S | re.M)
    if not match:
        return "", text.strip()
    return match[1].strip(), match[2].strip()


def description(front):
    """Read `description:` without a YAML library: plain, quoted or block
    form."""
    match = re.search(r"^description:[ \t]*(.*(?:\n[ \t]+.*)*)", front, re.M)
    if not match:
        return ""
    value = " ".join(line.strip() for line in match[1].splitlines())
    value = re.sub(r"^[>|][+-]?\s*", "", value).strip()
    if len(value) > 1 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    return value


def category(front):
    """Read `category:` (plain or quoted, trailing ` # comment` ignored);
    empty if the skill has none."""
    match = re.search(r"^category:(.*)$", front, re.M)
    if not match:
        return ""
    return re.sub(r"\s+#.*$", "", match[1]).strip().strip("\"'").strip()


def tracked_skills(skills_dir):
    """Return the skills whose SKILL.md git tracks. Others have no file on
    GitHub, so they get no link."""
    try:
        result = subprocess.run(
            ["git", "-C", str(skills_dir), "ls-files", "-z", "--", "."],
            capture_output=True,
            encoding="utf-8",
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return set()
    return {
        path.removesuffix("/SKILL.md")
        for path in result.stdout.split("\0")
        if path.endswith("/SKILL.md")
    }


def render_row(name, front, content, when, what, full, linked):
    locked = re.search(r"^disable-model-invocation:[ \t]*true\b", front, re.M)
    who = (
        '<span class="who you">You only</span>'
        if locked
        else '<span class="who">You or agent</span>'
    )
    n, when, what = map(html.escape, (name, when, what))
    cells = f"<td>{who}</td><td>{when}</td><td>{what}</td></tr>"
    url = html.escape(f"{REPO_URL}/skills/{name}/SKILL.md")
    link = f'<a href="{url}" target="_blank" rel="noopener"'
    if not full:
        label = f"<code>/{n}</code>"
        if linked:
            label = f"{link}>{label}</a>"
        row = f'<tr class="s"><td>{label}</td>{cells}'
        return row, bool(locked)
    # The name already opens the row, so the link sits beside it.
    source = (
        f' {link} class="gh" aria-label="/{n} on GitHub">↗</a>'
        if linked
        else ""
    )
    return (
        f'<tr class="s"><td><button type="button" class="t" '
        f'aria-expanded="false" aria-controls="d-{n}">'
        f"<code>/{n}</code></button>{source}</td>{cells}\n"
        f'<tr class="d" id="d-{n}" hidden><td colspan="4"><h2>Front '
        f"matter</h2><pre>{html.escape(front)}</pre>"
        f"<h2>Content</h2><pre>{html.escape(content)}</pre></td></tr>"
    ), bool(locked)


def build(skills_dir, full=True, updated=""):
    """Return the page as HTML.

    Args:
        skills_dir: The folder that holds one folder per skill.
        full: Whether each row expands to the text of its skill.
        updated: The text shown after "Last updated:".

    Returns:
        The whole HTML document.
    """
    skills = {}
    for folder in sorted(skills_dir.iterdir()):
        path = folder / "SKILL.md"
        if path.is_file():
            skills[folder.name] = split_skill(
                path.read_text(encoding="utf-8-sig", errors="replace")
            )

    known = {name for group in SUMMARIES.values() for name in group}
    groups = {title: dict(entries) for title, entries in SUMMARIES.items()}
    uncategorized = {}
    for name, (front, _) in skills.items():
        if name in known:
            continue
        title = category(front)
        target = (
            groups.setdefault(title, {})
            if title and title != "Uncategorized"
            else uncategorized
        )
        # A description is skill text, so the published copy omits it.
        what = description(front) if full else ""
        target[name] = ("Not summarized yet", what)
    groups["Uncategorized"] = uncategorized

    tracked = tracked_skills(skills_dir)
    bodies, locked_count = [], 0
    for title, entries in groups.items():
        rows = []
        for name, (when, what) in entries.items():
            if name not in skills:
                continue
            row, locked = render_row(
                name, *skills[name], when, what, full, name in tracked
            )
            rows.append(row)
            locked_count += locked
        if rows:
            header = (
                f'<tr class="group"><th '
                f'colspan="4">{html.escape(title)}</th></tr>'
            )
            bodies.append("\n".join(["<tbody>", header, *rows, "</tbody>"]))

    page = PAGE
    # @BODY@ goes last so that skill text containing a placeholder stays as
    # written.
    for key, value in (
        ("@ABOUT@", " Each skill expands to show its Markdown file." * full),
        ("@HINT@", " Select a skill name to read its file." * full),
        ("@UPDATED@", html.escape(updated)),
        ("@TOTAL@", len(skills)),
        ("@LOCKED@", locked_count),
        ("@OPEN@", len(skills) - locked_count),
        ("@BODY@", "\n".join(bodies)),
    ):
        page = page.replace(key, str(value))
    return page


def write_if_changed(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_file() and path.read_text(encoding="utf-8") == text:
        return
    # Replace in one step so two sessions starting together cannot leave half a
    # page.
    temp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    try:
        temp.write_text(text, encoding="utf-8")
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def write_stamped(path, skills_dir, full):
    """Write the page, moving its "Last updated" time only when it changes."""
    old = path.read_text(encoding="utf-8") if path.is_file() else ""
    match = re.search(r"Last updated: ([^<]+)</p>", old)
    kept = html.unescape(match[1]) if match else ""
    page = build(skills_dir, full, kept)
    if not match or page != old:
        now = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z")
        page = build(skills_dir, full, now)
    write_if_changed(path, page)


if __name__ == "__main__":
    root = Path.home() / ".agents"
    source, output = map(
        Path,
        sys.argv[1:]
        or (root / "skills", root / "docs" / "skill-cheat-sheet.html"),
    )
    write_stamped(output, source, True)
    published = output.with_name(f"{output.stem}-published{output.suffix}")
    write_stamped(published, source, False)
