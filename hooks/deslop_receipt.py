#!/usr/bin/env python3
"""Record or check that deslop finished on the current code.

The deslop skill's last step runs this with no arguments. It stores the id
of the work tree's content in the git dir, so any later edit voids it.

Usage: python deslop_receipt.py [--check] [REPO_DIR]
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hook_io  # noqa: E402

RECEIPT_NAME = "deslop-receipt"


def has_receipt(root: Path) -> bool:
    """Return True if the receipt matches the work tree as it is now."""
    receipt = hook_io.find_git_path(root, RECEIPT_NAME)
    if receipt is None or not receipt.is_file():
        return False
    tree = hook_io.snapshot_tree(root)
    return tree is not None and receipt.read_text().strip() == tree


def write_receipt(root: Path) -> bool:
    """Record the work tree as it is now. Return True on success."""
    receipt = hook_io.find_git_path(root, RECEIPT_NAME)
    tree = hook_io.snapshot_tree(root)
    if receipt is None or tree is None:
        return False
    receipt.write_text(tree + "\n")
    return True


def main(argv: list[str]) -> int:
    check = "--check" in argv
    paths = [a for a in argv if a != "--check"]
    root = hook_io.find_repo_root(Path(paths[0]) if paths else Path.cwd())
    if root is None:
        print("deslop_receipt: not inside a git repository", file=sys.stderr)
        return 1
    if check:
        if has_receipt(root):
            return 0
        print(
            "deslop_receipt: no deslop receipt for the current code. Run the "
            "deslop skill, then retry.",
            file=sys.stderr,
        )
        return 1
    if not write_receipt(root):
        print("deslop_receipt: could not write receipt", file=sys.stderr)
        return 1
    print(f"deslop receipt written for {root}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
