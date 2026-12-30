#!/usr/bin/env python3
"""Add the shared deny rules to Claude Code's user settings.

``cli/setup.sh`` runs this on a full setup. It only adds missing entries to
``permissions.deny`` in ``~/.claude/settings.json``, and leaves every other
setting and rule alone.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from register_hooks import load_config, write_config

DENY_RULES = (
    "Bash(git reset --hard*)",
    "Bash(git push --force*)",
    "Bash(git push -f*)",
    "Bash(git push * --force*)",
    "Bash(git push * -f*)",
    "PowerShell(git reset --hard*)",
    "PowerShell(git push --force*)",
    "PowerShell(git push -f*)",
    "PowerShell(git push * --force*)",
    "PowerShell(git push * -f*)",
    "Read(~/.ssh/**)",
)


def merge_deny_rules(path: Path) -> None:
    data = load_config(path)
    if data is None:
        return
    permissions = data.setdefault("permissions", {})
    if not isinstance(permissions, dict):
        print(
            f"  [warn] permissions in {path} is not an object", file=sys.stderr
        )
        return
    deny = permissions.setdefault("deny", [])
    if not isinstance(deny, list):
        print(
            f"  [warn] permissions.deny in {path} is not a list",
            file=sys.stderr,
        )
        return
    missing = [rule for rule in DENY_RULES if rule not in deny]
    if missing:
        deny.extend(missing)
        write_config(path, data)
    print(f"  [ok] {path} (added {len(missing)} deny rules)")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--home", type=Path, default=Path.home())
    args = parser.parse_args(argv)
    merge_deny_rules(args.home / ".claude" / "settings.json")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
