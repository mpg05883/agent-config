#!/usr/bin/env python3
"""Build docs/hooks.html from what scripts/register_hooks.py installs.

Run by a Claude Code SessionStart hook. Takes an optional `OUTPUT`
argument. Prints nothing, because SessionStart output enters the context.
Events and agents come from register_hooks.py, and each hook's details come
from its module docstring. Its "Last updated" time moves only when the rest
of the page changes.
"""

from __future__ import annotations

import ast
import html
import os
import re
import sys
from datetime import datetime
from pathlib import Path

AGENTS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AGENTS_DIR / "scripts"))
import register_hooks  # noqa: E402

REPO_URL = "https://github.com/mpg05883/agent-config/blob/main"

# script -> (what it does, can it block)
SUMMARIES = {
    "link_skills.py": ("Links shared skills into Claude Code", "No"),
    "build_cheatsheet.py": ("Rebuilds the skill cheat sheet", "No"),
    "build_hooks_page.py": ("Rebuilds this page", "No"),
    "pre_shell.py": (
        "Denies commit --no-verify. Holds a PR until deslop has run "
        "and, into main, handoff notes are gone",
        "Yes",
    ),
    "post_edit.py": (
        "Formats Python, wraps comments, checks line length",
        "Sends errors back",
    ),
    "done_check.py": (
        "Runs ruff and the repo's tests on changed code",
        "Yes, 3 tries",
    ),
    "task_check.py": (
        "Runs ruff and the repo's tests when a task is marked done",
        "Yes, exit 2",
    ),
    "protect_paths.py": (
        "Guards data, results, checkpoints and linked worktrees",
        "Yes",
    ),
    "protect_runs.py": (
        "Asks before --real and large job arrays",
        "Yes",
    ),
    "approve_prompt.py": (
        "Records your approve reply for a held Codex command",
        "No",
    ),
    "cleanup_merged.py": (
        "Deletes merged branches and worktrees. Off until --enable is run",
        "No",
    ),
    "publish_check.py": (
        "Asks Claude to republish a changed page",
        "Once per change",
    ),
}
EVENTS = {
    "SessionStart": "Session starts",
    "PreToolUse": "Before a tool call",
    "PostToolUse": "After a tool call",
    "Stop": "Agent stops",
    "TaskCompleted": "A task is marked done",
    "UserPromptSubmit": "You send a message",
}

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" \
content="width=device-width,initial-scale=1">
<title>Your hooks</title>
<meta name="claude:search" content="An overview of coding agent hooks: when \
each one fires, which agents run it and whether it can block. A table \
followed by the details of each hook.">
<style>
:root{--bg:#f7f9fb;--fg:#17212b;--muted:#586776;--line:#d5dde5;--band:#e8eef4;--accent:#0b6e8a}
@media \
(prefers-color-scheme:dark){:root{--bg:#10161c;--fg:#e4ebf2;--muted:#98a8b8;--line:#2a3743;--band:#1a242e;--accent:#5cc4df;color-scheme:dark}}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.45 \
system-ui,sans-serif}
main{max-width:1000px;margin:auto;padding:24px 16px}
h1{margin:0 0 4px;font-size:24px}h2{margin:28px 0 8px;font-size:17px}
p{margin:0 0 16px;color:var(--muted)}
a{color:var(--accent)}
.wrap{overflow-x:auto}table{border-collapse:collapse;width:100%;min-width:620px}
th,td{text-align:left;vertical-align:top;padding:7px 10px;border-bottom:1px \
solid var(--line)}
th{background:var(--band)}code,pre{font:13px/1.5 \
ui-monospace,Consolas,monospace}
pre{margin:0;padding:10px;background:var(--band);border-radius:6px;\
white-space:pre-wrap;overflow-wrap:anywhere}
</style></head><body><main>
<h1>Your hooks</h1>
<p>Last updated: @UPDATED@</p>
<p>A hook is a command that runs by itself at a fixed moment.</p>
<div class="wrap"><table><thead><tr><th>Hook</th><th>Fires</th><th>Agents</th>\
<th>Can block</th><th>What it does</th></tr></thead><tbody>
@ROWS@
</tbody></table></div>
@DETAILS@
</main></body></html>
"""


def collect_hooks(agents_dir: Path) -> dict[str, dict[str, list[str]]]:
    """Return every registered script with its events and agents.

    Args:
        agents_dir: The folder that holds ``hooks/`` and ``scripts/``.

    Returns:
        ``{script: {"events": [...], "agents": [...]}}`` in the order the
        scripts are first registered.
    """
    configs = {
        "Claude Code": register_hooks.build_claude_hooks(agents_dir),
        "Antigravity": register_hooks.build_agy_hooks(agents_dir),
        "Codex": register_hooks.build_codex_hooks(agents_dir),
    }
    found: dict[str, dict[str, list[str]]] = {}
    for agent, events in configs.items():
        for event, entries in events.items():
            for entry in entries:
                # Antigravity lists Stop handlers with no "hooks" level.
                for hook in entry.get("hooks", [entry]):
                    script = find_script(hook["command"])
                    info = found.setdefault(
                        script, {"events": [], "agents": []}
                    )
                    for key, value in (("events", event), ("agents", agent)):
                        if value not in info[key]:
                            info[key].append(value)
    return found


def find_script(command: str) -> str:
    """Return the file name of the script that a hook command runs."""
    words = command.replace('"', " ").replace("'", " ").split()
    return next(Path(w).name for w in words if w.endswith(".py"))


def find_source(agents_dir: Path, script: str) -> str:
    """Return the repo path of a hook script, or an empty string."""
    for folder in ("hooks", "scripts"):
        if (agents_dir / folder / script).is_file():
            return f"{folder}/{script}"
    return ""


def read_docstring(agents_dir: Path, source: str) -> str:
    """Return the module docstring of a hook script, or an empty string."""
    if not source:
        return ""
    tree = ast.parse((agents_dir / source).read_text(encoding="utf-8-sig"))
    return ast.get_docstring(tree) or ""


def render_link(source: str, label: str) -> str:
    """Return ``label`` linked to ``source`` on GitHub, if there is one."""
    if not source:
        return label
    url = html.escape(f"{REPO_URL}/{source}")
    return f'<a href="{url}" target="_blank" rel="noopener">{label}</a>'


def list_git_checks(agents_dir: Path) -> list[str]:
    """Return the checks that this repo's pre-commit hook runs."""
    path = agents_dir / ".githooks" / "pre-commit"
    if not path.is_file():
        return []
    setup = ("#", "set ", "cd ", "export ", "unset ")
    return [
        line
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith(setup)
    ]


def build(agents_dir: Path, updated: str = "") -> str:
    """Return the page as HTML.

    Args:
        agents_dir: The folder that holds ``hooks/`` and ``scripts/``.
        updated: The text shown after "Last updated:".

    Returns:
        The whole HTML document.
    """
    rows, details = [], []
    for script, info in collect_hooks(agents_dir).items():
        source = find_source(agents_dir, script)
        docstring = read_docstring(agents_dir, source)
        first_line = docstring.split("\n", 1)[0]
        what, blocks = SUMMARIES.get(script, (first_line, "Not stated"))
        cells = (
            ", ".join(EVENTS.get(e, e) for e in info["events"]),
            ", ".join(info["agents"]),
            blocks,
            what,
        )
        name = html.escape(script)
        rows.append(
            f"<tr><td>{render_link(source, f'<code>{name}</code>')}</td>"
            + "".join(f"<td>{html.escape(cell)}</td>" for cell in cells)
            + "</tr>"
        )
        details.append(
            f"<h2>{render_link(source, name)}</h2>\n"
            f"<pre>{html.escape(docstring)}</pre>"
        )
    checks = list_git_checks(agents_dir)
    if checks:
        details.append(
            f"<h2>{render_link('.githooks/pre-commit', 'Git pre-commit hook')}"
            " (~/.agents)</h2>\n<pre>"
            f"{html.escape(chr(10).join(checks))}</pre>"
        )
    # Details go last so that a docstring holding a placeholder stays as is.
    return (
        PAGE.replace("@UPDATED@", html.escape(updated))
        .replace("@ROWS@", "\n".join(rows))
        .replace("@DETAILS@", "\n".join(details))
    )


def write_if_changed(path: Path, text: str) -> None:
    """Replace the file in one step, only when its content differs.

    Args:
        path: The file to write.
        text: The new content.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_file() and path.read_text(encoding="utf-8") == text:
        return
    temp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    try:
        temp.write_text(text, encoding="utf-8")
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def write_stamped(path: Path, agents_dir: Path) -> None:
    """Write the page, moving its "Last updated" time only when it changes."""
    old = path.read_text(encoding="utf-8") if path.is_file() else ""
    match = re.search(r"Last updated: ([^<]+)</p>", old)
    page = build(agents_dir, html.unescape(match[1]) if match else "")
    if not match or page != old:
        now = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z")
        page = build(agents_dir, now)
    write_if_changed(path, page)


if __name__ == "__main__":
    output = (
        Path(sys.argv[1])
        if sys.argv[1:]
        else AGENTS_DIR / "docs" / "hooks.html"
    )
    write_stamped(output, AGENTS_DIR)
