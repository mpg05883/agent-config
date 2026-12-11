#!/usr/bin/env python3
"""Link every skill in ~/.agents/skills into ~/.claude/skills.

Run by a Claude Code SessionStart hook, and by setup.sh with explicit
`SOURCE DEST` arguments. Adds missing links, replaces dangling ones, and
upgrades a Windows junction that points at the same skill to a symbolic
link. Anything else already at the destination is left alone.

Links are symbolic links everywhere. Windows allows them without admin
rights only in Developer Mode, so there the script falls back to a
junction when the symlink is refused. Prints nothing, because
SessionStart output enters the context.
"""

import os
import sys
from pathlib import Path


def _is_junction(path):
    isjunction = getattr(os.path, "isjunction", None)  # Python 3.12+
    return bool(isjunction and isjunction(path))


def _same_target(link, skill):
    try:
        return os.path.samefile(link, skill)
    except OSError:
        return False


def _make_link(skill, link):
    """Create a directory symlink, or a junction on Windows if refused."""
    try:
        os.symlink(skill, link, target_is_directory=True)
    except OSError:
        if os.name != "nt":
            raise
        import _winapi

        _winapi.CreateJunction(str(skill), str(link))


def _upgrade_junction(skill, link):
    """Swap a junction for a symlink, leaving the junction if that fails."""
    tmp = link.with_name(link.name + ".symlink-tmp")
    if os.path.lexists(tmp):
        return
    try:
        os.symlink(skill, tmp, target_is_directory=True)
    except OSError:
        return  # no symlink rights: keep the working junction
    os.rmdir(link)  # removes only the junction, never the skill's files
    os.replace(tmp, link)


def link_skills(source, dest):
    dest.mkdir(parents=True, exist_ok=True)
    for skill in source.iterdir():
        link = dest / skill.name
        if not (skill / "SKILL.md").is_file():
            continue
        if os.path.lexists(link):
            if not os.path.exists(link):
                os.unlink(link)  # dangling link: its target is gone
            elif _is_junction(link) and _same_target(link, skill):
                _upgrade_junction(skill, link)
                continue
            else:
                continue
        _make_link(skill, link)


if __name__ == "__main__":
    defaults = (Path.home() / ".agents" / "skills", Path.home() / ".claude" / "skills")
    link_skills(*map(Path, sys.argv[1:] or defaults))
