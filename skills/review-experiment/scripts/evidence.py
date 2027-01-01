"""Build a bounded review copy and fingerprint exactly what was reviewed."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import re
import subprocess
from pathlib import Path

LIMIT = 64 * 1024**2
EXCLUDED = {
    ".git",
    ".venv",
    "__pycache__",
    "node_modules",
    "checkpoints",
    ".ssh",
    ".aws",
    ".worktrees",
    ".cache",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "wandb-cache",
    "secrets",
    ".secrets",
    ".env",
}


def git(root: Path, *args: str) -> str:
    """Query Git without refreshing the source index.

    Args:
        root: Source repository.
        args: Git subcommand and arguments.

    Returns:
        Git output as UTF-8 text.
    """
    return (
        subprocess.check_output(
            ["git", "--no-optional-locks", *args],
            cwd=root,
        )
        .decode("utf-8", errors="replace")
        .rstrip("\n")
    )


def allowed(path: Path) -> bool:
    """Check a relative evidence path before opening it.

    Args:
        path: Repository-relative path.

    Returns:
        Whether this file is eligible for review.
    """
    parts = [p.casefold() for p in path.parts]
    return bool(parts) and not (
        path.is_absolute()
        or ".." in parts
        or parts[0] == "data"
        or parts[:2] == ["notes", "meetings"]
        or EXCLUDED.intersection(parts)
        or any(p.startswith(".env") for p in parts)
        or parts[-1].endswith((".pem", ".key", ".pfx", ".kdbx"))
        or parts[-1] in {"credentials.json", "secrets.json", "id_rsa"}
    )


def _source(root: Path, path: Path) -> bool:
    """Do not follow links or junctions out of the source snapshot."""
    return (
        allowed(path.relative_to(root))
        and path.resolve() == path.absolute()
        and path.resolve().is_relative_to(root)
        and path.is_file()
    )


def _summarize_csv(data):
    """Supply bounded arithmetic checks to reviewers without shell access."""
    try:
        rows = csv.reader(io.StringIO(data.decode("utf-8-sig")), strict=True)
        header = next(rows)
        if len(header) > 100 or len(set(header)) != len(header):
            return {"skipped": "wide or ambiguous header"}
        stats = [
            {"finite": 0, "blank": 0, "sum": 0.0, "other": 0} for _ in header
        ]
        count = 0
        for row in rows:
            count += 1
            if len(row) != len(header):
                return {"skipped": "ragged CSV"}
            for cell, stat in zip(row, stats, strict=True):
                if not cell.strip():
                    stat["blank"] += 1
                    continue
                try:
                    value = float(cell)
                except ValueError:
                    value = math.nan
                if math.isfinite(value):
                    stat["finite"] += 1
                    stat["sum"] += value
                else:
                    stat["other"] += 1
        for stat in stats:
            if not math.isfinite(stat["sum"]):
                stat["sum"] = None
        return {
            "rows": count,
            "columns": dict(zip(header, stats, strict=True)),
        }
    except (csv.Error, UnicodeError, StopIteration):
        return {"skipped": "empty or unreadable CSV"}


def _files(root, out, names, dest):
    """Read eligible files once, omitting oversized evidence explicitly."""
    total = 0
    hashes = {}
    excluded = []
    for name in sorted(set(names)):
        path = root / name
        if not _source(root, path) or path.stat().st_size > LIMIT:
            excluded.append(name)
            continue
        total += path.stat().st_size
        if total > 768 * 1024**2:
            raise ValueError("Evidence too large. Select one run directory.")
        data = path.read_bytes()
        hashes[name] = hashlib.sha256(data).hexdigest()
        if out:
            copy = out / dest / name
            copy.parent.mkdir(parents=True, exist_ok=True)
            copy.write_bytes(data)
            if dest != "source" and path.suffix.lower() == ".csv":
                summary = out / "checks" / dest / (name + ".json")
                summary.parent.mkdir(parents=True, exist_ok=True)
                summary.write_text(
                    json.dumps(_summarize_csv(data), indent=2),
                    encoding="utf8",
                )
    return hashes, excluded


def _diff(root, base):
    """Restrict patches to eligible tracked files, including deletions."""
    changes = git(
        root, "diff", "--no-renames", "--name-only", "-z", base, "--"
    )
    paths = [
        n
        for n in changes.split("\0")
        if n and allowed(Path(n)) and "results" not in Path(n).parts
    ]
    patches = []
    for i in range(0, len(paths), 60):
        patches.append(
            git(
                root,
                "--literal-pathspecs",
                "diff",
                "--no-ext-diff",
                "--no-renames",
                "--no-textconv",
                base,
                "--",
                *paths[i : i + 60],
            )
        )
    patch = "\n".join(patches)
    if len(patch) > LIMIT:
        raise ValueError("Diff too large for an independent review")
    return paths, patch


def collect(
    root: Path, reg: dict, results: str | None, out: Path | None = None
) -> dict:
    """Collect the source, approved plan, changes and optional run evidence.

    Args:
        root: Absolute worktree path.
        reg: Registration with pinned original plan.
        results: Directory relative to the experiment results root.
        out: Optional isolated copy destination.

    Returns:
        Snapshot fingerprint and metadata.
    """
    base = git(root, "merge-base", reg["base"], "HEAD")
    head = git(root, "rev-parse", "HEAD")
    branch = git(root, "branch", "--show-current")
    if branch != reg["branch"]:
        raise ValueError("Worktree branch differs from registration")
    untracked = git(root, "ls-files", "-z", "--others", "--exclude-standard")
    tracked = git(root, "ls-files", "-z")
    names = [
        n
        for n in (tracked + untracked).split("\0")
        if n and allowed(Path(n)) and "results" not in Path(n).parts
    ]
    source, omitted = _files(root, out, names, "source")
    if reg["plan"] not in source:
        raise ValueError("Current plan inaccessible or excluded")
    paths, patch = _diff(root, base)
    launch = None
    historical = ""
    parent = root / "experiments" / reg["experiment"] / "results"
    extras = {}
    folders = ["dev"] if results is None else ["figures", "wandb"]
    for folder in folders:
        child = parent / folder
        if results == "." or not child.is_dir():
            continue
        if not child.resolve().is_relative_to(parent.resolve()):
            raise ValueError("Unsafe output link")
        names = [
            p.relative_to(parent).as_posix()
            for p in child.rglob("*")
            if p.is_file() and allowed(p.relative_to(child))
        ]
        hashes, skipped = _files(
            parent.resolve(), out, names, "related-results"
        )
        extras.update(hashes)
        omitted.extend("related-results/" + n for n in skipped)
    files = {}
    if results is not None:
        rel = Path(results)
        if rel.is_absolute() or ".." in rel.parts or "dev" in rel.parts:
            raise ValueError("Select a full run relative to results/")
        run = (parent / rel).resolve()
        if not run.is_relative_to(parent.resolve()) or not run.is_dir():
            raise ValueError("Missing or unsafe results directory")
        # Review records live in results/reviews and are not evidence.
        skip = {"dev", "legacy"}
        if run == parent.resolve():
            skip.add("reviews")
        elif run.is_relative_to(parent.resolve() / "reviews"):
            raise ValueError("Review records are not a run")
        selected = []
        for p in run.rglob("*"):
            name = p.relative_to(run)
            if name.parts[0] not in skip and allowed(name) and p.is_file():
                selected.append(name.as_posix())
        files, skipped = _files(run, out, selected, "outputs")
        omitted.extend("outputs/" + n for n in skipped)
        if not files:
            raise ValueError("No readable run evidence")
        if "run.json" in files:
            meta = json.loads((run / "run.json").read_bytes())
            conf = meta.get("config") or {}
            if (
                meta.get("dev")
                or conf.get("dev")
                or conf.get(
                    "experiment", meta.get("experiment", reg["experiment"])
                )
                != reg["experiment"]
            ):
                raise ValueError("Development or mismatched run")
            sha = next(
                (
                    meta[k]
                    for k in ("git_commit", "git_sha", "code_commit", "commit")
                    if meta.get(k)
                ),
                None,
            )
            if isinstance(sha, str) and re.fullmatch("[a-fA-F0-9]{7,40}", sha):
                try:
                    launch = git(
                        root, "rev-parse", "--verify", sha + "^{commit}"
                    )
                except subprocess.CalledProcessError:
                    launch = None
                if launch:
                    _, historical = _diff(root, launch)
    info = dict(
        launch_commit=launch,
        related_count=len(extras),
        experiment=reg["experiment"],
        branch=branch,
        commit=head,
        merge_base=base,
        plan=reg["plan"],
        approved_sha256=reg["approved_sha256"],
        current_plan_sha256=source[reg["plan"]],
        results=results,
        untracked=[n for n in untracked.split("\0") if n in source],
        omitted=omitted,
        changed=paths,
        output_count=len(files),
    )
    payload = json.dumps(
        [reg, info, source, files, patch, extras, historical], sort_keys=True
    )
    info["fingerprint"] = hashlib.sha256(payload.encode()).hexdigest()
    if out:
        if launch:
            (out / "since-launch.diff").write_text(historical, encoding="utf8")
        (out / "changes.diff").write_text(patch, encoding="utf8")
        (out / "manifest.json").write_text(
            json.dumps(dict(info, outputs=files, related=extras), indent=2),
            encoding="utf8",
        )
        (out / "approved-plan.md").write_bytes(reg["approved_plan"].encode())
    return info
