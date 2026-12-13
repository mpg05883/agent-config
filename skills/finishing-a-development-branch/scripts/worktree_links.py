#!/usr/bin/env python3
"""Cross-platform safe worktree symlink/junction scanner and unlinker.

Usage:
    python worktree_links.py scan <worktree_path>
    python worktree_links.py unlink <worktree_path>

Exit codes:
    0 - Success (scan: zero links/errors; unlink: all links removed and
    verified) 1 - Error (invalid/unregistered worktree, main worktree, unknown
    reparse point, or I/O error) 2 - Links found (scan) or links still remain
    after unlink
"""

from __future__ import annotations

import argparse
import os
import stat
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

IS_WINDOWS = sys.platform == "win32"

FILE_ATTRIBUTE_DIRECTORY = getattr(stat, "FILE_ATTRIBUTE_DIRECTORY", 0x10)
FILE_ATTRIBUTE_REPARSE_POINT = getattr(
    stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x0400
)
IO_REPARSE_TAG_MOUNT_POINT = getattr(
    stat, "IO_REPARSE_TAG_MOUNT_POINT", 0xA0000003
)
IO_REPARSE_TAG_SYMLINK = getattr(stat, "IO_REPARSE_TAG_SYMLINK", 0xA000000C)


@dataclass(frozen=True)
class LinkEntry:
    path: str
    kind: str  # "symlink", "dir_symlink", "junction"
    is_dir_link: bool


@dataclass
class ScanResult:
    links: list[LinkEntry]
    unknown_reparse: list[tuple[str, int]]
    errors: list[str]


def _norm_resolved(path: str | Path) -> str:
    return os.path.normcase(os.path.realpath(os.fspath(path)))


def _norm_lexical(path: str | Path) -> str:
    # abspath collapses ".." without following links, which resolve()
    # does not. The containment check below depends on that.
    return os.path.normcase(os.path.abspath(os.fspath(path)))  # noqa: PTH100


def _is_strictly_inside(root: str, candidate: str) -> bool:
    norm_root = _norm_lexical(root)
    norm_candidate = _norm_lexical(candidate)
    if norm_candidate == norm_root:
        return False
    try:
        return os.path.commonpath([norm_root, norm_candidate]) == norm_root
    except ValueError:
        return False


def verify_linked_worktree(worktree_path: str) -> str:
    """Verify worktree_path exists, is a registered linked worktree, and is not
    MAIN_ROOT.

    Returns the resolved canonical path to the worktree root.
    Raises RuntimeError on any verification failure.
    """
    if not Path(worktree_path).exists():
        raise RuntimeError(f"Worktree path does not exist: {worktree_path}")
    if not Path(worktree_path).is_dir():
        raise RuntimeError(
            f"Worktree path is not a directory: {worktree_path}"
        )

    resolved_target = os.path.realpath(worktree_path)
    norm_target = os.path.normcase(resolved_target)

    try:
        proc = subprocess.run(
            [
                "git",
                "-C",
                resolved_target,
                "worktree",
                "list",
                "--porcelain",
                "-z",
            ],
            capture_output=True,
            check=False,
        )
    except OSError as exc:
        raise RuntimeError(f"Failed to invoke git: {exc}") from exc

    if proc.returncode != 0:
        stderr = proc.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(
            f"git worktree list failed (exit {proc.returncode}) for "
            f"{resolved_target}: {stderr}"
        )

    worktrees: list[str] = []
    for record in proc.stdout.split(b"\x00"):
        if record.startswith(b"worktree "):
            raw_path = os.fsdecode(record[len(b"worktree ") :])
            worktrees.append(raw_path)

    if not worktrees:
        raise RuntimeError("No worktrees reported by git worktree list.")

    main_root = _norm_resolved(worktrees[0])
    if norm_target == main_root:
        raise RuntimeError(
            f"Refusing to operate on main worktree (MAIN_ROOT): "
            f"{resolved_target}"
        )

    linked_roots = {_norm_resolved(wt) for wt in worktrees[1:]}
    if norm_target not in linked_roots:
        raise RuntimeError(
            f"Path is not a registered linked worktree root: {resolved_target}"
        )

    return resolved_target


def _classify_windows_lstat(
    path: str, st: os.stat_result
) -> tuple[LinkEntry | None, int | None, bool]:
    """Classify a Windows path from os.lstat().

    Returns (link_entry, unknown_reparse_tag, should_descend).
    Never returns should_descend=True for any reparse point or symlink.
    """
    attrs = getattr(st, "st_file_attributes", 0)
    if attrs & FILE_ATTRIBUTE_REPARSE_POINT:
        tag = getattr(st, "st_reparse_tag", 0)
        is_dir = bool(attrs & FILE_ATTRIBUTE_DIRECTORY)
        if tag == IO_REPARSE_TAG_MOUNT_POINT:
            return (
                LinkEntry(path=path, kind="junction", is_dir_link=True),
                None,
                False,
            )
        if tag == IO_REPARSE_TAG_SYMLINK:
            kind = "dir_symlink" if is_dir else "symlink"
            return (
                LinkEntry(path=path, kind=kind, is_dir_link=is_dir),
                None,
                False,
            )
        return None, tag, False

    if stat.S_ISLNK(st.st_mode):
        is_dir = bool(attrs & FILE_ATTRIBUTE_DIRECTORY)
        kind = "dir_symlink" if is_dir else "symlink"
        return LinkEntry(path=path, kind=kind, is_dir_link=is_dir), None, False

    return None, None, stat.S_ISDIR(st.st_mode)


def scan_worktree(worktree_root: str) -> ScanResult:
    """Non-descending recursive scan of a verified linked worktree."""
    links: list[LinkEntry] = []
    unknown_reparse: list[tuple[str, int]] = []
    errors: list[str] = []

    stack: list[str] = [worktree_root]

    while stack:
        current_dir = stack.pop()
        try:
            with os.scandir(current_dir) as it:
                entries = list(it)
        except OSError as exc:
            errors.append(f"scandir failed on {current_dir}: {exc}")
            continue

        for entry in entries:
            entry_path = entry.path
            try:
                st = os.lstat(entry_path)
            except OSError as exc:
                errors.append(f"lstat failed on {entry_path}: {exc}")
                continue

            if IS_WINDOWS:
                link_entry, unknown_tag, should_descend = (
                    _classify_windows_lstat(entry_path, st)
                )
                if link_entry is not None:
                    links.append(link_entry)
                elif unknown_tag is not None:
                    unknown_reparse.append((entry_path, unknown_tag))
                elif should_descend and entry.name != ".git":
                    stack.append(entry_path)
            else:
                if entry.is_symlink() or stat.S_ISLNK(st.st_mode):
                    links.append(
                        LinkEntry(
                            path=entry_path, kind="symlink", is_dir_link=False
                        )
                    )
                elif stat.S_ISDIR(st.st_mode) and entry.name != ".git":
                    stack.append(entry_path)

    links.sort(key=lambda item: item.path)
    unknown_reparse.sort(key=lambda item: item[0])
    return ScanResult(
        links=links, unknown_reparse=unknown_reparse, errors=errors
    )


def _unlink_entry(worktree_root: str, item: LinkEntry) -> str | None:
    """Safely unlink a single discovered symlink/junction without recursion.

    Returns an error string on failure, or None on success.
    """
    if not _is_strictly_inside(worktree_root, item.path):
        return f"Refusing to unlink path outside worktree: {item.path}"

    try:
        st = os.lstat(item.path)
    except OSError as exc:
        return f"lstat failed before unlink on {item.path}: {exc}"

    if IS_WINDOWS:
        rechecked, unknown_tag, _ = _classify_windows_lstat(item.path, st)
        if unknown_tag is not None:
            return (
                f"Refusing to unlink unknown reparse point "
                f"(0x{unknown_tag:08X}): {item.path}"
            )
        if rechecked is None:
            return f"Refusing to unlink non-link path: {item.path}"
        try:
            if rechecked.is_dir_link:
                Path(item.path).rmdir()
            else:
                Path(item.path).unlink()
        except OSError as exc:
            return f"Failed to unlink {rechecked.kind} {item.path}: {exc}"
    else:
        if not stat.S_ISLNK(st.st_mode):
            return f"Refusing to unlink non-symlink path: {item.path}"
        try:
            Path(item.path).unlink()
        except OSError as exc:
            return f"Failed to unlink symlink {item.path}: {exc}"

    return None


def _report_scan(result: ScanResult) -> None:
    for item in result.links:
        print(f"{item.kind}\t{item.path}")
    for path, tag in result.unknown_reparse:
        print(
            f"ERROR: unknown reparse point (tag=0x{tag:08X}), not descending: "
            f"{path}",
            file=sys.stderr,
        )
    for err in result.errors:
        print(f"ERROR: {err}", file=sys.stderr)


def cmd_scan(worktree_path: str) -> int:
    try:
        root = verify_linked_worktree(worktree_path)
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    result = scan_worktree(root)
    _report_scan(result)

    if result.errors or result.unknown_reparse:
        return 1
    if result.links:
        return 2
    return 0


def cmd_unlink(worktree_path: str) -> int:
    try:
        root = verify_linked_worktree(worktree_path)
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    initial = scan_worktree(root)
    if initial.errors or initial.unknown_reparse:
        _report_scan(initial)
        return 1

    unlink_errors: list[str] = []
    for item in initial.links:
        try:
            target = str(Path(item.path).readlink())
        except OSError:
            target = ""
        err = _unlink_entry(root, item)
        if err is not None:
            unlink_errors.append(err)
        else:
            print(f"unlinked\t{item.kind}\t{item.path}\t{target}")

    for err in unlink_errors:
        print(f"ERROR: {err}", file=sys.stderr)

    # Immediately re-scan to verify zero links remain.
    verify = scan_worktree(root)
    if verify.links or verify.unknown_reparse or verify.errors:
        if verify.links:
            print("ERROR: links still remain after unlink:", file=sys.stderr)
            for item in verify.links:
                print(f"  {item.kind}\t{item.path}", file=sys.stderr)
        for path, tag in verify.unknown_reparse:
            print(
                f"ERROR: unknown reparse point (tag=0x{tag:08X}): {path}",
                file=sys.stderr,
            )
        for err in verify.errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return (
            1
            if (unlink_errors or verify.errors or verify.unknown_reparse)
            else 2
        )

    if unlink_errors:
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Safely scan or unlink symlinks and Windows junctions inside a "
            "linked git worktree."
        )
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_scan = sub.add_parser(
        "scan", help="Scan a linked worktree for symlinks/junctions."
    )
    p_scan.add_argument(
        "worktree_path", help="Path to the registered linked worktree root."
    )

    p_unlink = sub.add_parser(
        "unlink",
        help=(
            "Unlink all symlinks/junctions in a linked worktree and re-verify."
        ),
    )
    p_unlink.add_argument(
        "worktree_path", help="Path to the registered linked worktree root."
    )

    args = parser.parse_args(argv)
    if args.command == "scan":
        return cmd_scan(args.worktree_path)
    if args.command == "unlink":
        return cmd_unlink(args.worktree_path)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
