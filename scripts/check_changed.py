"""Lint and test only what a commit or push changes.

Usage: python scripts/check_changed.py commit
       python scripts/check_changed.py push < <ref lines from git>
"""

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# A change to one of these can affect any test.
RUN_ALL = {"pyproject.toml", "uv.lock", "conftest.py"}
ZERO = "0" * 40


def _git(
    *args: str, root: Path = ROOT, env: dict[str, str] | None = None
) -> list[str]:
    """Return the non-empty output lines of a git command."""
    done = subprocess.run(
        ["git", "-c", "core.quotePath=false", *args],
        cwd=root,
        env=env,
        capture_output=True,
        encoding="utf-8",
        check=True,
    )
    return [line for line in done.stdout.splitlines() if line]


def list_pushed(refs: list[str], root: Path = ROOT) -> set[str]:
    """Return the files changed by the commits a push sends.

    Args:
        refs: Lines of "local_ref local_sha remote_ref remote_sha".
        root: Repository root.

    Returns:
        Changed paths. A deleted branch contributes none.
    """
    paths: set[str] = set()
    for line in refs:
        _, local, _, remote = line.split()
        if local == ZERO:
            continue
        known = (
            remote != ZERO
            and subprocess.run(
                ["git", "cat-file", "-e", remote],
                cwd=root,
                capture_output=True,
            ).returncode
            == 0
        )
        # A new branch is compared with where it left main.
        base = (
            remote
            if known
            else _git("merge-base", "origin/main", local, root=root)[0]
        )
        paths.update(
            _git("diff", "--name-only", "--no-renames", base, local, root=root)
        )
    return paths


def select_tests(changed: set[str], root: Path = ROOT) -> list[str] | None:
    """Pick the test files related to the changed files.

    A test is related if it changed, or if it names a changed file or a
    module that imports a changed module.

    Args:
        changed: Repo-relative paths.
        root: Repository root.

    Returns:
        Test paths, or None to run the whole suite.
    """
    if any(Path(p).name in RUN_ALL for p in changed):
        return None
    sources = {
        p: (root / p).read_text(encoding="utf-8", errors="replace")
        for p in _git("ls-files", "*.py", root=root)
        if not p.startswith("tests/") and (root / p).is_file()
    }
    modules = {Path(p).stem for p in changed if p.endswith(".py")}
    todo = list(modules)
    while todo:
        name = re.escape(todo.pop())
        imports = re.compile(
            rf"^\s*(?:from\s+{name}\b|import\s+(?:[\w.]+,\s*)*{name}\b)", re.M
        )
        for path, text in sources.items():
            stem = Path(path).stem
            if stem not in modules and imports.search(text):
                modules.add(stem)
                todo.append(stem)
    # A module must be imported or named as a file, so that a common word
    # such as "review" does not select every test that mentions it.
    patterns = []
    for name in map(re.escape, sorted(modules)):
        patterns.append(
            rf"\b(?:import|from)\s+{name}\b|(?<!\w){name}\.py\b"
            rf"|[\"']{name}[\"']"
        )
    for path in sorted(changed):
        if not path.endswith(".py"):
            name = re.escape(Path(path).name)
            patterns.append(rf"(?<!\w){name}(?!\w)")
    related = re.compile("|".join(patterns) or r"(?!)")
    selected = []
    for test in sorted((root / "tests").glob("test_*.py")):
        path = test.relative_to(root).as_posix()
        if path in changed or related.search(
            test.read_text(encoding="utf-8", errors="replace")
        ):
            selected.append(path)
    return selected


def main(argv: list[str] | None = None) -> int:
    """Run ruff and pytest on the changed files.

    Args:
        argv: "commit" or "push". Defaults to the command line.

    Returns:
        Zero if every check passes.
    """
    mode = (sys.argv[1:] if argv is None else argv)[0]
    if mode == "commit":
        # Only this diff reads the hook's index. Popping the variable keeps
        # it from the tests, which make their own repos.
        index = os.environ.pop("HOOK_INDEX_FILE", "")
        env = {**os.environ, "GIT_INDEX_FILE": index} if index else None
        diff = ("diff", "--cached", "--name-only", "--no-renames")
        changed = set(_git(*diff, env=env))
    else:
        changed = list_pushed(sys.stdin.read().splitlines())
    if not changed:
        print("No changed files to check.")
        return 0
    python = sorted(
        p for p in changed if p.endswith(".py") and (ROOT / p).is_file()
    )
    commands = []
    if python:
        ruff = ["uv", "run", "ruff"]
        commands.append([*ruff, "check", "--force-exclude", *python])
        commands.append(
            [*ruff, "format", "--check", "--force-exclude", *python]
        )
    tests = select_tests(changed)
    if tests is None:
        commands.append(["uv", "run", "pytest", "-q"])
    elif tests:
        commands.append(["uv", "run", "pytest", "-q", *tests])
    else:
        print("No tests relate to these files.")
    for command in commands:
        print("$", " ".join(command), flush=True)
        if code := subprocess.run(command, cwd=ROOT).returncode:
            return code
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
