#!/usr/bin/env python3
"""SessionStart hook: delete branches and worktrees that have merged.

A branch counts as merged when a merged pull request has its name and last
commit, or when it has commits of its own that were merged into the default
branch with a merge commit. Its worktree goes too, if nothing would be lost.

It deletes nothing until ``--enable`` is run once. ``--preview`` prints what
it would do in the current repo.

Usage:
    cleanup_merged.py [--agent codex|agy] [--preview | --enable | --disable]
"""

from __future__ import annotations

import argparse
import contextlib
import filecmp
import io
import json
import os
import re
import ssl
import subprocess
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

HOOKS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(HOOKS_DIR))
sys.path.insert(
    0,
    str(
        HOOKS_DIR.parent
        / "skills"
        / "finishing-a-development-branch"
        / "scripts"
    ),
)
import hook_io  # noqa: E402
import worktree_links  # noqa: E402

# Repos that cleanup never touches.
EXCLUDED_REPOS = ("cpsc5800project",)
# Repos whose branches and worktrees from the first run are always kept.
KEEP_EXISTING_REPOS = ("MTBench", "mtbench-resubmission")
CACHE_NAMES = (
    ".venv",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".mypy_cache",
)
MAX_REPORT_LINES = 15
# A worktree hook's lock on a worktree with links; unlinking makes it safe.
LINK_LOCK = "linked to the main checkout"
GH_TIMEOUT = 15


@dataclass
class Worktree:
    path: Path
    branch: str
    locked: bool = False


def find_config_file() -> Path:
    """Return the file that holds the enable switch and the keep lists."""
    return Path(
        os.environ.get("AGENTS_CLEANUP_CONFIG")
        or Path.home() / ".agents-cleanup.json"
    )


def read_config() -> dict:
    """Return the saved settings, or empty ones."""
    try:
        config = json.loads(find_config_file().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        config = {}
    return config if isinstance(config, dict) else {}


def write_config(config: dict) -> None:
    """Save the settings."""
    path = find_config_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")


def list_worktrees(root: Path) -> list[Worktree]:
    """Return the repo's worktrees, the main checkout first."""
    listed = hook_io.run_git(root, "worktree", "list", "--porcelain") or ""
    trees = []
    for block in listed.split("\n\n"):
        fields = dict(
            line.partition(" ")[::2] for line in block.splitlines() if line
        )
        if "worktree" in fields:
            branch = fields.get("branch", "").removeprefix("refs/heads/")
            reason = fields.get("locked")
            trees.append(
                Worktree(
                    Path(fields["worktree"]),
                    branch,
                    reason not in (None, LINK_LOCK),
                )
            )
    return trees


def find_repo_names(root: Path, main_dir: Path) -> set[str]:
    """Return the names the repo goes by: its folder and its remote."""
    url = hook_io.run_git(root, "remote", "get-url", "origin") or ""
    remote = url.rstrip("/").removesuffix(".git").split("/")[-1]
    return {main_dir.name.lower(), remote.lower()} - {""}


def find_default_branch(root: Path, branches: list[str]) -> str | None:
    """Return the branch that pull requests normally merge into."""
    head = hook_io.run_git(
        root, "symbolic-ref", "--short", "refs/remotes/origin/HEAD"
    )
    if head:
        return head.partition("/")[2]
    return next(
        (name for name in ("main", "master") if name in branches), None
    )


def get_github_token() -> str | None:
    """Return a GitHub token from env or `gh auth token`, or None."""
    for var in ("GH_TOKEN", "GITHUB_TOKEN"):
        val = os.environ.get(var, "").strip()
        if val:
            return val
    try:
        result = subprocess.run(
            ["gh", "auth", "token"],
            capture_output=True,
            text=True,
            timeout=GH_TIMEOUT,
        )
        return (
            result.stdout.strip() or None if result.returncode == 0 else None
        )
    except (OSError, subprocess.TimeoutExpired):
        return None


def read_pull_requests_api(root: Path) -> list[dict] | None:
    """Fetch pull requests via GitHub REST API with SSL_CERT_FILE support."""
    url = hook_io.run_git(root, "remote", "get-url", "origin") or ""
    match = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?$", url)
    token = get_github_token() if match else None
    if not match or not token:
        return None
    req = urllib.request.Request(
        f"https://api.github.com/repos/{match.group(1)}"
        "/pulls?state=all&per_page=100",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "agents-cleanup-merged",
        },
    )
    ca = os.environ.get("SSL_CERT_FILE") or os.environ.get(
        "REQUESTS_CA_BUNDLE"
    )
    ctx = (
        ssl.create_default_context(cafile=ca)
        if ca
        else ssl.create_default_context()
    )
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=GH_TIMEOUT) as r:
            raw = json.loads(r.read().decode("utf-8"))
    except (OSError, ValueError, urllib.error.URLError):
        return None
    if not isinstance(raw, list):
        return None
    return [
        {
            "headRefName": pr["head"]["ref"],
            "headRefOid": pr["head"]["sha"],
            "baseRefName": pr["base"]["ref"],
            "state": (
                "MERGED"
                if pr.get("merged_at")
                else str(pr.get("state", "")).upper()
            ),
        }
        for pr in raw
        if isinstance(pr, dict) and "head" in pr and "base" in pr
    ]


def read_pull_requests(root: Path) -> list[dict] | None:
    """Return the repo's pull requests, or None if GitHub cannot tell."""
    command = [
        "gh",
        "pr",
        "list",
        "--state",
        "all",
        "--limit",
        "300",
        "--json",
        "headRefName,headRefOid,baseRefName,state",
    ]
    try:
        result = subprocess.run(
            command,
            cwd=str(root),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=GH_TIMEOUT,
        )
        if result.returncode == 0:
            return json.loads(result.stdout)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        pass
    return read_pull_requests_api(root)


def find_merge_parents(root: Path, default: str) -> set[str]:
    """Return the tips that merge commits brought into the default branch."""
    log = hook_io.run_git(
        root, "log", "--merges", "--first-parent", "--format=%P", default, "--"
    )
    return {
        parent
        for line in (log or "").splitlines()
        for parent in line.split()[1:]
    }


def has_own_commits(root: Path, branch: str) -> bool:
    """Return True if a commit was ever made on the branch itself."""
    log = hook_io.run_git(
        root, "reflog", "show", "--format=%gs", f"refs/heads/{branch}", "--"
    )
    return any(line.startswith("commit") for line in (log or "").splitlines())


def judge_branch(
    root: Path,
    branch: str,
    tip: str,
    default: str,
    pulls: list[dict] | None,
    merge_parents: set[str],
) -> tuple[bool, str]:
    """Decide whether a branch has merged.

    Returns:
        Whether it may be deleted, and the reason. An empty reason means
        there is nothing worth reporting.
    """
    for pull in pulls or []:
        if pull.get("state") != "OPEN":
            continue
        if pull.get("headRefName") == branch:
            return False, "has an open PR"
        if pull.get("baseRefName") == branch:
            return False, "is the base of an open PR"
    if any(
        pull.get("state") == "MERGED"
        and pull.get("headRefName") == branch
        and pull.get("headRefOid") == tip
        for pull in pulls or []
    ):
        return True, "PR merged"
    if tip in merge_parents and has_own_commits(root, branch):
        return True, "merged into " + default
    if (
        hook_io.run_git(root, "merge-base", "--is-ancestor", tip, default)
        is not None
    ):
        return False, f"is inside {default} but shows no merge of its own"
    return False, ""


def is_in_use(folder: Path) -> str | None:
    """Return why a worktree looks busy, or None."""
    wanted = str(folder).replace("\\", "/").lower().rstrip("/")
    if os.name == "nt":
        command = [
            "powershell",
            "-NoProfile",
            "-Command",
            "Get-CimInstance Win32_Process | "
            'ForEach-Object { "$($_.ProcessId) $($_.CommandLine)" }',
        ]
    else:
        command = ["ps", "-eo", "pid,args"]
    try:
        listed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            errors="replace",
            timeout=20,
        ).stdout
    except (OSError, subprocess.TimeoutExpired):
        return "could not list running processes"
    for line in listed.splitlines():
        pid, _, args = line.strip().partition(" ")
        if pid != str(os.getpid()) and wanted in (
            args.replace("\\", "/").lower()
        ):
            return f"process {pid} refers to it"
    for link in Path("/proc").glob("[0-9]*/cwd"):
        try:
            if link.readlink().is_relative_to(folder):
                return "a process is running inside it"
        except OSError:
            continue
    try:
        jobs = subprocess.run(
            ["squeue", "--me", "-h", "-o", "%Z"],
            capture_output=True,
            text=True,
            timeout=20,
        )
    except FileNotFoundError:
        return None
    except (OSError, subprocess.TimeoutExpired):
        return "could not list Slurm jobs"
    if jobs.returncode != 0:
        return "could not list Slurm jobs"
    if any(Path(j).is_relative_to(folder) for j in jobs.stdout.splitlines()):
        return "a Slurm job uses it"
    return None


def is_held(folder: Path) -> str | None:
    """Return why a worktree's folder cannot be renamed on Windows, or None.

    Windows does not list a process's working directory, but it refuses to
    rename a folder that one is in. Removing such a worktree would delete
    its files and only then fail on the folder.
    """
    if os.name != "nt":
        return None
    probe = folder.with_name(folder.name + ".cleanup-probe")
    try:
        folder.rename(probe)
    except OSError:
        return "a process is running inside it or has a file open there"
    probe.rename(folder)
    return None


def find_hidden_file(folder: Path) -> str | None:
    """Return a file whose edits ``git status`` is told to ignore, or None."""
    listed = hook_io.run_git(
        folder, "-c", "core.quotePath=false", "ls-files", "-v"
    )
    if listed is None:
        return "git ls-files failed"
    for line in listed.splitlines():
        tag, _, name = line.partition(" ")
        # "S" is skip-worktree, and a lower-case tag is assume-unchanged.
        if (tag == "S" or tag.islower()) and (folder / name).exists():
            return f"has a file that git status skips: {name}"
    return None


def is_env_copy(folder: Path, name: str) -> bool:
    """Return True if name is a ``.env`` identical to the main checkout's."""
    trees = list_worktrees(folder)
    if name != ".env" or not trees:
        return False
    try:
        main_env = trees[0].path / ".env"
        return filecmp.cmp(folder / ".env", main_env, shallow=False)
    except OSError:
        return False


def find_loss(folder: Path) -> str | None:
    """Return what removing the worktree would destroy, or None."""
    scan = worktree_links.scan_worktree(str(folder))
    if scan.errors or scan.unknown_reparse:
        return "it could not be scanned for links"
    links = [
        Path(link.path).relative_to(folder).as_posix() for link in scan.links
    ]
    status = hook_io.run_git(
        folder,
        "-c",
        "core.quotePath=false",
        "status",
        "--porcelain",
        "--ignored",
        "--untracked-files=all",
    )
    if status is None:
        return "git status failed"
    for line in status.splitlines():
        # run_git strips the output, so the first line may lose a space.
        code, _, name = line.strip().partition(" ")
        name = name.strip().strip('"').rstrip("/")
        if any(name == link or name.startswith(link + "/") for link in links):
            continue
        if code == "!!" and (
            any(part in CACHE_NAMES for part in Path(name).parts)
            or name.endswith(".pyc")
        ):
            continue
        if code == "!!" and is_env_copy(folder, name):
            continue
        kind = "ignored file" if code == "!!" else "uncommitted change"
        return f"has an {kind}: {name}"
    return find_hidden_file(folder)


def check_worktree(tree: Worktree, cwd: Path) -> str | None:
    """Return why a worktree must stay, or None if it may be removed."""
    path = tree.path
    if tree.locked:
        return "its worktree is locked"
    if not path.is_dir():
        return "its worktree folder is missing"
    if cwd.resolve().is_relative_to(path.resolve()):
        return "you are working in it"
    parts = path.parts
    if ".claude" in parts and "worktrees" in parts:
        return "the desktop app manages its worktree"
    return find_loss(path) or is_in_use(path) or is_held(path)


def resolve_orca_cli() -> str:
    """Return the Orca CLI executable name for this environment."""
    if command := os.environ.get("ORCA_CLI_COMMAND"):
        return command
    if os.environ.get("ORCA_DEV_REPO_ROOT"):
        return "orca-dev"
    if sys.platform.startswith("linux") and not os.environ.get(
        "ORCA_TERMINAL_HANDLE"
    ):
        return "orca-ide"
    return "orca"


def remove_via_orca(root: Path, tree: Worktree) -> bool:
    """Ask Orca to remove an unlinked worktree. Return True if removed."""
    try:
        result = subprocess.run(
            [
                resolve_orca_cli(),
                "worktree",
                "rm",
                "--worktree",
                f"path:{tree.path.resolve()}",
            ],
            cwd=str(root),
            capture_output=True,
            text=True,
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 0 and not tree.path.exists()


def remove_worktree(root: Path, tree: Worktree) -> str | None:
    """Unlink, then remove a worktree. Return why it failed, or None."""
    links = worktree_links.scan_worktree(str(tree.path)).links
    output = io.StringIO()
    with (
        contextlib.redirect_stdout(output),
        contextlib.redirect_stderr(output),
    ):
        code = worktree_links.cmd_unlink(str(tree.path))
    if code != 0:
        return "its links could not be removed"
    # A link may have stood where git tracks files, such as data/.gitkeep.
    for link in links:
        part = Path(link.path).relative_to(tree.path).as_posix()
        if hook_io.run_git(tree.path, "ls-files", "--", part):
            hook_io.run_git(tree.path, "checkout", "--", part)
    # Fails harmlessly if the worktree was never locked.
    hook_io.run_git(root, "worktree", "unlock", str(tree.path))
    if remove_via_orca(root, tree):
        return None
    if hook_io.run_git(root, "worktree", "remove", str(tree.path)) is None:
        return "git refused to remove its worktree, after unlinking it"
    return None


def clean_repo(cwd: Path, preview: bool) -> list[str]:
    """Delete the merged branches and worktrees of the repo holding cwd.

    Args:
        cwd: A folder inside the repo.
        preview: Report only, and delete nothing.

    Returns:
        One line for each branch worth reporting.
    """
    root = hook_io.find_repo_root(cwd)
    if root is None:
        return []
    listed = hook_io.run_git(
        root, "for-each-ref", "--format=%(refname:short) %(objectname)",
        "refs/heads",
    )  # fmt: skip
    branches = dict(line.split() for line in (listed or "").splitlines())
    trees = list_worktrees(root)
    if len(branches) < 2 or not trees:
        return []
    names = find_repo_names(root, trees[0].path)
    if names & {name.lower() for name in EXCLUDED_REPOS}:
        return ["this repo is excluded from cleanup"] if preview else []
    default = find_default_branch(root, list(branches))
    if default not in branches:
        return []

    config = read_config()
    key = str(trees[0].path.resolve())
    keep = config.setdefault("keep", {})
    if key not in keep and names & {n.lower() for n in KEEP_EXISTING_REPOS}:
        keep[key] = sorted(branches)
        write_config(config)
    kept = set(keep.get(key, []))

    pulls = read_pull_requests(root)
    merge_parents = find_merge_parents(root, default)
    by_branch = {tree.branch: tree for tree in trees[1:] if tree.branch}
    report = []
    for branch, tip in branches.items():
        if branch in (default, trees[0].branch):
            continue
        merged, reason = judge_branch(
            root, branch, tip, default, pulls, merge_parents
        )
        if branch in kept:
            if preview:
                report.append(f"keep          {branch}   on the keep list")
            continue
        if not merged:
            if reason or preview:
                report.append(
                    f"keep          {branch}   {reason or 'not merged'}"
                )
            continue
        tree = by_branch.get(branch)
        blocked = check_worktree(tree, cwd) if tree else None
        if not blocked and not preview:
            blocked = remove_worktree(root, tree) if tree else None
            # The tip is checked again, so a new commit is never lost.
            if not blocked and (
                hook_io.run_git(
                    root, "update-ref", "-d", f"refs/heads/{branch}", tip
                )
                is None
            ):
                blocked = "git could not delete it"
        if blocked:
            report.append(f"keep          {branch}   {reason}, but {blocked}")
        else:
            verb = "would delete" if preview else "deleted     "
            with_tree = " and its worktree" if tree else ""
            report.append(f"{verb}  {branch}   {reason}{with_tree}")
    return report


def set_enabled(enabled: bool) -> None:
    """Turn real deletion on or off."""
    config = read_config()
    config["enabled"] = enabled
    write_config(config)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--agent", default="claude")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--preview", action="store_true")
    group.add_argument("--enable", action="store_true")
    group.add_argument("--disable", action="store_true")
    args = parser.parse_args(argv)

    if args.enable or args.disable:
        set_enabled(args.enable)
        print(f"cleanup deletion {'on' if args.enable else 'off'}")
        return 0
    if args.preview:
        lines = clean_repo(Path.cwd(), preview=True)
        print("\n".join(lines) or "nothing to report")
        return 0

    payload = hook_io.read_payload()
    workspaces = payload.get("workspacePaths") or []
    cwd = Path(
        str(
            payload.get("cwd") or (workspaces[0] if workspaces else Path.cwd())
        )
    )
    # Until it is enabled, the hook stays silent and changes nothing.
    lines = (
        clean_repo(cwd, preview=False) if read_config().get("enabled") else []
    )
    if args.agent == "agy":
        print("{}")
        return 0
    if lines:
        shown = lines[:MAX_REPORT_LINES]
        if len(lines) > len(shown):
            shown.append(f"and {len(lines) - len(shown)} more")
        print("Branch cleanup:\n" + "\n".join(shown))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
