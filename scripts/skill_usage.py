#!/usr/bin/env python3
"""Report which shared skills get used, to decide which ones to remove.

Sources (all already recorded by the tools, so no tracking hook is needed):
  - Claude Code: `skillUsage` in ~/.claude.json (lifetime count, last use).
  - Codex: sessions in ~/.codex/sessions that invoke a skill or open its
    installed SKILL.md. Non-interactive `codex exec` runs are skipped.
  - Antigravity: transcripts in ~/.gemini/antigravity/brain/*/
    .system_generated/logs/transcript.jsonl that invoke a skill via slash
    command or open its installed SKILL.md with read_file/view_file.
Only this machine is counted. Grok, web chat and remote hosts are not, so
web/skills/ is left out. Requires Python 3.12+.

Verdicts:
  KEEP    used within the window
  NEW     added within the window, too early to judge
  CHECK   unused, but referenced elsewhere or not linked into Claude Code
  REMOVE? unused and nothing points to it

Suggestions (printed after the table, never applied; this script is read-only):
  DELETE   verdict REMOVE?: unused and nothing points to it
  DISABLE  verdict CHECK on an agent-invocable skill: add
           `disable-model-invocation: true` to stop its permanent context load
  PROMOTE  user-only skill used at least PROMOTE_PER_WEEK times a week (README
           threshold): remove `disable-model-invocation` so agents can invoke
           it. Claude Code keeps only a lifetime count, so for a skill used in
           the window that count is used as an upper bound.

Usage: python scripts/skill_usage.py [--days 30]
"""

import argparse
import json
import re
import subprocess
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HOME = Path.home()
SKILL_ROOTS = ("skills", "skills-extra/non-claude", "skills-extra/gemini")
VERDICTS = ("REMOVE?", "CHECK", "NEW", "KEEP")
PROMOTE_PER_WEEK = 5

# Installed copies only: URLs, builtin skills and plugin caches must not
# credit a local skill.
OPENED_SKILL_RE = re.compile(
    r"\.(?:agents|codex|claude|gemini[\\/]+config)[\\/]+"
    r"(?:skills-extra[\\/]+(?:non-claude|gemini)|web[\\/]+skills|"
    r"(?:non-(?:coding|claude)-)?skills)[\\/]+"
    r"([\w.-]+)[\\/]+SKILL\.md"
)
AGY_SKILL_TAG_RE = re.compile(r"<SKILL>(.*?)</SKILL>", re.DOTALL)
AGY_READ_TOOLS = frozenset({"read_file", "view_file"})


def find_skills(repo):
    """Map skill name to its directory, skipping archived skills."""
    return {
        path.parent.name: path.parent
        for root in SKILL_ROOTS
        for path in (repo / root).rglob("SKILL.md")
        if "archive" not in path.parts
    }


def claude_usage(name, usage):
    """Return (count, last used epoch seconds) across a skill's Claude
    aliases."""
    entries = [
        entry
        for key, entry in usage.items()
        if key in (name, f"anthropic-skills:{name}")
        or key.startswith(f"{name}:")
    ]
    count = sum(entry["usageCount"] for entry in entries)
    last = max((entry["lastUsedAt"] / 1000 for entry in entries), default=0)
    return count, last


def codex_usage(names, sessions_dir, since):
    """Count recent interactive Codex sessions that used each skill."""
    counts = dict.fromkeys(names, 0)
    invoked = re.compile(r"\s*<skill>\s*<name>([\w.-]+)</name>")
    for path in sessions_dir.rglob("*.jsonl"):
        if path.stat().st_mtime < since:
            continue
        used = set()
        with path.open(encoding="utf-8", errors="replace") as lines:
            for line in lines:
                if not any(
                    k in line for k in ("SKILL.md", "<skill>", "session_meta")
                ):
                    continue
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    continue
                payload = record.get("payload") or {}
                kind = payload.get("type")
                if record.get("type") == "session_meta":
                    # Skip automated runs, and skill maintenance inside this
                    # repo.
                    cwd = Path(payload.get("cwd") or ".")
                    if payload.get("originator") == "codex_exec":
                        break
                    if cwd.is_relative_to(REPO):
                        break
                elif kind in ("function_call", "custom_tool_call"):
                    call = (
                        payload.get("arguments") or payload.get("input") or ""
                    )
                    used.update(OPENED_SKILL_RE.findall(str(call)))
                elif kind == "message" and payload.get("role") == "user":
                    for part in payload.get("content") or []:
                        match = invoked.match(part.get("text") or "")
                        if match:
                            used.add(match.group(1))
        for name in used & counts.keys():
            counts[name] += 1
    return counts


def antigravity_usage(names, brain_dir, since):
    """Count recent Antigravity sessions that used each skill.

    Args:
        names: Iterable of tracked skill names.
        brain_dir: Antigravity brain directory (~/.gemini/antigravity/brain).
        since: Cutoff epoch timestamp; older transcripts are skipped.

    Returns:
        Dict mapping each skill name to the number of sessions using it.
    """
    counts = dict.fromkeys(names, 0)
    if not brain_dir.is_dir():
        return counts
    for path in brain_dir.glob("*/.system_generated/logs/transcript.jsonl"):
        try:
            if path.stat().st_mtime < since:
                continue
        except OSError:
            continue
        used = set()
        try:
            lines = path.open(encoding="utf-8", errors="replace")
        except OSError:
            continue
        with lines:
            for line in lines:
                if "SKILL.md" not in line:
                    continue
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    continue
                kind = record.get("type")
                if kind == "USER_INPUT":
                    content = str(record.get("content") or "")
                    for block in AGY_SKILL_TAG_RE.findall(content):
                        used.update(OPENED_SKILL_RE.findall(block))
                elif kind == "PLANNER_RESPONSE":
                    for call in record.get("tool_calls") or ():
                        if call.get("name") not in AGY_READ_TOOLS:
                            continue
                        args = call.get("args") or {}
                        for value in args.values():
                            used.update(OPENED_SKILL_RE.findall(str(value)))
        for name in used & counts.keys():
            counts[name] += 1
    return counts


def referrers(name, skills, repo):
    """List the files that point to a skill as `name` or /name."""
    escaped = re.escape(name)
    pattern = re.compile(rf"`/?{escaped}`|(?<![\w/.-])/{escaped}(?![\w/.-])")
    sources = {"AGENTS.md": repo / "AGENTS.md"}
    sources.update({k: v / "SKILL.md" for k, v in skills.items() if k != name})
    return [
        label
        for label, path in sources.items()
        if path.is_file() and pattern.search(path.read_text(encoding="utf-8"))
    ]


def added_at(path, repo):
    """Epoch seconds of the first commit of a skill, or its folder timestamp if
    uncommitted."""
    log = subprocess.run(
        [
            "git",
            "log",
            "--diff-filter=A",
            "--format=%at",
            "--",
            str(path / "SKILL.md"),
        ],
        cwd=repo,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    return int(log[-1]) if log else path.stat().st_ctime


def verdict(used_recently, is_new, is_referenced):
    if used_recently:
        return "KEEP"
    if is_new:
        return "NEW"
    return "CHECK" if is_referenced else "REMOVE?"


def is_user_only(path):
    """True if the skill's frontmatter sets disable-model-invocation: true."""
    text = (path / "SKILL.md").read_text(encoding="utf-8")
    match = re.match(r"---\r?\n(.*?)\r?\n---", text, re.DOTALL)
    return bool(
        match
        and re.search(
            r"^disable-model-invocation:\s*true\s*$",
            match.group(1),
            re.MULTILINE,
        )
    )


def suggest(result, user_only, window_uses, days):
    """Return a (action, reason) suggestion for a skill, or None."""
    if result == "REMOVE?":
        return "DELETE", "unused and nothing points to it"
    if result == "CHECK" and not user_only:
        return "DISABLE", "unused but referenced; make it user-only"
    per_week = window_uses * 7 / days
    if user_only and per_week >= PROMOTE_PER_WEEK:
        return "PROMOTE", (
            f"~{per_week:.1f} uses/week (>= {PROMOTE_PER_WEEK}); "
            "remove disable-model-invocation"
        )
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--days", type=int, default=30)
    days = parser.parse_args().days
    since = time.time() - days * 86400

    config = HOME / ".claude.json"
    usage = {}
    if config.is_file():
        usage = json.loads(config.read_text(encoding="utf-8")).get(
            "skillUsage", {}
        )
    skills = find_skills(REPO)
    codex = codex_usage(skills, HOME / ".codex" / "sessions", since)
    antigravity = antigravity_usage(
        skills, HOME / ".gemini" / "antigravity" / "brain", since
    )

    rows = []
    suggestions = []
    for name, path in skills.items():
        count, last = claude_usage(name, usage)
        refs = referrers(name, skills, REPO)
        if (
            path.parent == REPO / "skills"
            and not (HOME / ".claude/skills" / name).exists()
        ):
            refs.insert(0, "not linked in Claude")
        result = verdict(
            last >= since or codex[name] > 0 or antigravity[name] > 0,
            added_at(path, REPO) >= since,
            refs,
        )
        recent_claude = count if last >= since else 0
        advice = suggest(
            result,
            is_user_only(path),
            recent_claude + codex[name] + antigravity[name],
            days,
        )
        if advice:
            suggestions.append((name, *advice))
        last_text = (
            time.strftime("%Y-%m-%d", time.localtime(last))
            if last
            else "never"
        )
        more = f" +{len(refs) - 2}" if len(refs) > 2 else ""
        rows.append(
            (
                VERDICTS.index(result),
                name,
                result,
                count,
                last_text,
                codex[name],
                antigravity[name],
                ", ".join(refs[:2]) + more or "-",
            )
        )

    print(f"# Skill usage, last {days} days ({time.strftime('%Y-%m-%d')})\n")
    print("This machine's Claude Code, Codex and Antigravity only.\n")
    totals = [f"{sum(r[2] == v for r in rows)} {v}" for v in VERDICTS]
    print(f"{len(rows)} skills: {', '.join(totals)}\n")
    print(
        "| Skill | Verdict | Claude (lifetime) | Claude last used "
        f"| Codex ({days}d) | Antigravity ({days}d) | Referenced by |"
    )
    print("|---|---|---|---|---|---|---|")
    for row in sorted(rows):
        print("| " + " | ".join(map(str, row[1:])) + " |")

    if suggestions:
        print("\n## Suggestions (not applied)\n")
        for name, action, reason in sorted(
            suggestions, key=lambda x: (x[1], x[0])
        ):
            print(f"- {action} `{name}`: {reason}")


if __name__ == "__main__":
    main()
