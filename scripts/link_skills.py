#!/usr/bin/env python3
"""Link every skill in ~/.agents/skills into ~/.claude/skills.

Run by a Claude Code SessionStart hook, and by setup.sh with explicit
`SOURCE DEST` arguments. Adds missing links, replaces dangling ones, and
upgrades a Windows junction that points at the same skill to a symbolic
link. Anything else already at the destination is left alone.

Links are symbolic links everywhere. Windows allows them without admin
rights only in Developer Mode, so there the script falls back to a
junction when the symlink is refused. Prints nothing and never raises,
because SessionStart output enters the context: a skill that fails to
link is skipped and retried on the next run.
"""

import os
import stat
import sys
from pathlib import Path

TMP_SUFFIX = ".symlink-tmp"  # new symlink, before it takes the link's name
OLD_SUFFIX = ".junction-old"  # old junction, set aside during the swap
ERROR_PRIVILEGE_NOT_HELD = (
    1314  # Windows refused the symlink: no Developer Mode
)


# Cluster login nodes run Python older than 3.12, which has no
# Path.is_junction() or Path.exists(follow_symlinks=False).
def _is_junction(path):
    try:
        info = path.lstat()
    except OSError:
        return False
    mount_point = getattr(stat, "IO_REPARSE_TAG_MOUNT_POINT", None)
    return getattr(info, "st_reparse_tag", None) == mount_point is not None


def _remove_link(path):
    """Remove a symlink or junction itself, never the folder it points at."""
    if _is_junction(path):
        path.rmdir()
    else:
        path.unlink()


def _symlink_refused(error):
    return getattr(error, "winerror", None) == ERROR_PRIVILEGE_NOT_HELD


def _make_link(skill, link):
    """Create a directory symlink, or a junction if Windows refuses it."""
    try:
        link.symlink_to(skill, target_is_directory=True)
    except OSError as error:
        if os.name != "nt" or not _symlink_refused(error):
            raise
        import _winapi

        _winapi.CreateJunction(str(skill), str(link))


def _upgrade_junction(skill, link):
    """Swap a junction for a symlink; on any failure the junction stays."""
    tmp = link.with_name(link.name + TMP_SUFFIX)
    old = link.with_name(link.name + OLD_SUFFIX)
    try:
        tmp.symlink_to(skill, target_is_directory=True)
    except OSError:
        return  # no symlink rights: keep the working junction
    link.replace(old)  # renames the junction itself
    try:
        tmp.replace(link)
    except OSError:
        old.replace(link)  # put the junction back
        _remove_link(tmp)
        raise
    old.rmdir()  # removes only the junction, never the skill's files


def _clean_leftovers(dest):
    """Remove temp links a killed run left behind, restoring a set-aside
    junction."""
    for entry in dest.iterdir():
        if not (entry.is_symlink() or _is_junction(entry)):
            continue
        if entry.name.endswith(OLD_SUFFIX):
            link = entry.with_name(entry.name[: -len(OLD_SUFFIX)])
            if not os.path.lexists(link):
                entry.replace(link)
                continue
            _remove_link(entry)
        elif entry.name.endswith(TMP_SUFFIX):
            _remove_link(entry)


def _link_one(skill, link):
    if os.path.lexists(link):
        if not link.exists():
            _remove_link(link)  # dangling link: its target is gone
        elif _is_junction(link) and link.samefile(skill):
            _upgrade_junction(skill, link)
            return
        else:
            return
    _make_link(skill, link)


def link_skills(source, dest):
    dest.mkdir(parents=True, exist_ok=True)
    try:
        _clean_leftovers(dest)
    except OSError:
        pass
    for skill in source.iterdir():
        if not (skill / "SKILL.md").is_file():
            continue
        try:
            _link_one(skill, dest / skill.name)
        except OSError:
            continue  # leave this skill as it was; the next run retries


if __name__ == "__main__":
    defaults = (
        Path.home() / ".agents" / "skills",
        Path.home() / ".claude" / "skills",
    )
    try:
        link_skills(*map(Path, sys.argv[1:] or defaults))
    except OSError:
        pass
