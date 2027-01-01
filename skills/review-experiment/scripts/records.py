"""Locate review records where removing a worktree cannot delete them."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4

from evidence import git

# What makes two registrations the same piece of work.
IDENTITY = ("implementer", "base", "branch", "plan", "approved_sha256")


def find_main_root(root: Path) -> Path:
    """Return the main checkout of the repository that holds root.

    Args:
        root: Any worktree of the repository.

    Returns:
        The main checkout, which outlives its linked worktrees.
    """
    first = git(root, "worktree", "list", "--porcelain").splitlines()[0]
    return Path(first.removeprefix("worktree ")).resolve()


def find_folder(main: Path, name: str, branch: str) -> Path:
    """Return where one experiment branch keeps its review records.

    Args:
        main: The main checkout.
        name: Experiment directory name, or ``*`` to glob all of them.
        branch: Branch that was registered.

    Returns:
        The folder, which may not exist yet.
    """
    reviews = main / "experiments" / name / "results" / "reviews"
    return reviews / quote(branch, safe="")


def hide_from_git(folder: Path) -> None:
    """Keep records out of git status in repos that track results/.

    Args:
        folder: A branch folder from find_folder.
    """
    folder.mkdir(parents=True, exist_ok=True)
    ignore = folder.parent / ".gitignore"
    if not ignore.exists():
        ignore.write_text("*\n", encoding="utf8")


def _copy_newer(source, destination):
    """Copy a record unless the destination is as new, keeping its time."""
    target = Path(destination)
    if (
        not target.exists()
        or Path(source).stat().st_mtime_ns > target.stat().st_mtime_ns
    ):
        # Renamed into place, so an interrupted copy is never taken as whole.
        temp = target.with_name(f"{target.name}.{uuid4().hex[:8]}.tmp")
        shutil.copy2(source, temp)
        temp.replace(target)


def _read_identity(folder):
    """Return a registration's identity, or None if there is none."""
    try:
        data = json.loads((folder / "registration.json").read_bytes())
        return [data[key] for key in IDENTITY]
    except (OSError, ValueError, KeyError, TypeError):
        return None


def adopt_records(main: Path, store: Path) -> tuple[list[Path], list[Path]]:
    """Copy records that were saved inside a git directory.

    The originals stay. Running it again copies only what changed.

    Args:
        main: The main checkout.
        store: An ``experiment-reviews`` folder in a git directory.

    Returns:
        The experiment folders copied, and those left because they have no
        registration or clash with a different one.
    """
    copied, skipped = [], []
    for source in sorted(p for p in store.glob("*") if p.is_dir()):
        identity = _read_identity(source)
        if identity is None:
            skipped.append(source)
            continue
        folder = find_folder(
            main, source.name, identity[IDENTITY.index("branch")]
        )
        if _read_identity(folder) not in (None, identity):
            skipped.append(source)
            continue
        hide_from_git(folder)
        shutil.copytree(
            source, folder, copy_function=_copy_newer, dirs_exist_ok=True
        )
        copied.append(source)
    return copied, skipped


def adopt_worktree_records(root: Path, main: Path) -> None:
    """Copy this worktree's own old records, so none are overlooked.

    Args:
        root: Worktree being worked in.
        main: The main checkout.
    """
    store = root / git(root, "rev-parse", "--git-path", "experiment-reviews")
    adopt_records(main, store)


def find_old_stores(root: Path) -> list[Path]:
    """Return every ``experiment-reviews`` folder in the git directories.

    Args:
        root: Any worktree of the repository.

    Returns:
        The main checkout's folder and each linked worktree's.
    """
    common = (root / git(root, "rev-parse", "--git-common-dir")).resolve()
    stores = [common, *sorted((common / "worktrees").glob("*"))]
    return [
        p / "experiment-reviews"
        for p in stores
        if (p / "experiment-reviews").is_dir()
    ]
