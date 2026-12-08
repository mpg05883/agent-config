#!/usr/bin/env python3
"""Report which shared skills get used, to decide which ones to remove.

Sources (both already recorded by the tools, so no tracking hook is needed):
  - Claude Code: `skillUsage` in ~/.claude.json (lifetime count, last use).
  - Codex: sessions in ~/.codex/sessions whose tool calls open a SKILL.md.
Gemini and Grok usage is not counted (gemini-skills/ is left out for that reason).

Verdicts:
  KEEP    used within the window
  NEW     added within the window, too early to judge
  CHECK   unused, but AGENTS.md or another skill points to it
  REMOVE? unused and nothing points to it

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
SKILL_ROOTS = ("skills", "non-coding-skills", "non-claude-skills")
VERDICTS = ("REMOVE?", "CHECK", "NEW", "KEEP")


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
    keys = (name, f"anthropic-skills:{name}", f"{name}:{name}")
    entries = [usage[key] for key in keys if key in usage]
    count = sum(entry["usageCount"] for entry in entries)
    last = max((entry["lastUsedAt"] / 1000 for entry in entries), default=0)
    return count, last


def codex_usage(names, sessions_dir, since):
    """Count recent Codex sessions that opened each skill's SKILL.md."""
    counts = dict.fromkeys(names, 0)
    pattern = re.compile(r"skills[\\/]+(?:[\w.-]+[\\/]+)*?([\w.-]+)[\\/]+SKILL\.md")
    for path in sessions_dir.rglob("*.jsonl"):
        if path.stat().st_mtime < since:
            continue
        used = set()
        with path.open(encoding="utf-8", errors="replace") as lines:
            for line in lines:
                if "SKILL.md" not in line and '"session_meta"' not in line:
                    continue
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    continue
                payload = record.get("payload") or {}
                if record.get("type") == "session_meta":
                    # Work inside this repo is skill maintenance, not skill
                    # use.
                    if Path(payload.get("cwd") or ".").is_relative_to(REPO):
                        break
                elif payload.get("type") in ("function_call", "custom_tool_call"):
                    call = payload.get("arguments") or payload.get("input") or ""
                    used.update(pattern.findall(str(call)))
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
    """Epoch seconds of the first commit of a skill, or its folder creation if uncommitted."""
    log = subprocess.run(
        ["git", "log", "--diff-filter=A", "--format=%at", "--",
         str(path / "SKILL.md")],
        cwd=repo, capture_output=True, text=True, check=True,
    ).stdout.split()
    return int(log[-1]) if log else path.stat().st_ctime


def verdict(used_recently, is_new, is_referenced):
    if used_recently:
        return "KEEP"
    if is_new:
        return "NEW"
    return "CHECK" if is_referenced else "REMOVE?"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--days", type=int, default=30)
    days = parser.parse_args().days
    since = time.time() - days * 86400

    config = json.loads((HOME / ".claude.json").read_text(encoding="utf-8"))
    usage = config.get("skillUsage", {})
    skills = find_skills(REPO)
    codex = codex_usage(skills, HOME / ".codex" / "sessions", since)

    rows = []
    for name, path in skills.items():
        count, last = claude_usage(name, usage)
        refs = referrers(name, skills, REPO)
        result = verdict(
            last >= since or codex[name] > 0, added_at(path, REPO) >= since, refs
        )
        last_text = time.strftime("%Y-%m-%d", time.localtime(last)) if last else "never"
        more = f" +{len(refs) - 2}" if len(refs) > 2 else ""
        rows.append((VERDICTS.index(result), name, result, count, last_text,
                     codex[name], ", ".join(refs[:2]) + more or "-"))

    print(f"# Skill usage, last {days} days ({time.strftime('%Y-%m-%d')})\n")
    totals = [f"{sum(r[2] == v for r in rows)} {v}" for v in VERDICTS]
    print(f"{len(rows)} skills: {', '.join(totals)}\n")
    print("| Skill | Verdict | Claude (lifetime) | Claude last used "
          f"| Codex sessions ({days}d) | Referenced by |")
    print("|---|---|---|---|---|---|")
    for row in sorted(rows):
        print("| " + " | ".join(map(str, row[1:])) + " |")


if __name__ == "__main__":
    main()
