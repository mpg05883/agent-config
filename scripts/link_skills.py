#!/usr/bin/env python3
"""Link every skill in ~/.agents/skills into ~/.claude/skills.

Run by a Claude Code SessionStart hook, and by setup.sh with explicit
`SOURCE DEST` arguments. Only adds missing or dangling
links: anything else already at the destination is left alone. Windows uses junctions, which need no
admin rights. Prints nothing, because SessionStart output enters the context.
"""

import os
import sys
from pathlib import Path


def link_skills(source, dest):
    dest.mkdir(parents=True, exist_ok=True)
    for skill in source.iterdir():
        link = dest / skill.name
        if not (skill / "SKILL.md").is_file():
            continue
        if os.path.lexists(link):
            if os.path.exists(link):
                continue
            os.unlink(link)  # dangling link: its target is gone
        if os.name == "nt":
            import _winapi

            _winapi.CreateJunction(str(skill), str(link))
        else:
            link.symlink_to(skill, target_is_directory=True)


if __name__ == "__main__":
    defaults = (Path.home() / ".agents" / "skills", Path.home() / ".claude" / "skills")
    link_skills(*map(Path, sys.argv[1:] or defaults))
