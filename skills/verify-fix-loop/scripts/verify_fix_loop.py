"""Standalone verify-and-fix loop for Antigravity `run_workflow`.

Stages:
  1. Baseline gate (verification-before-completion); fix baseline first if red.
  2. Risk router inspects git diff against base_ref and picks verifiers.
  3. Parallel fresh verification agents (isolated branches for writers).
  4. Fix loop (hard cap: 2 rounds) + re-verify only failing checks.
  5. Local-only fix commit (Commit 2, never `git push`) + structured summary.
"""

import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

KNOWN_VERIFIERS = (
    "code-review",
    "property-based-testing",
    "blast-radius",
    "interrogate",
)
MAX_FIX_ROUNDS = 2
EMPTY_TREE_SHA = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
SKILLS_DIR = (Path.home() / ".agents" / "skills").resolve()
WORKTREE_LINKS_SCRIPT = (
    SKILLS_DIR
    / "finishing-a-development-branch"
    / "scripts"
    / "worktree_links.py"
)


def skill_path(name):
    return (SKILLS_DIR / name / "SKILL.md").as_posix()


def run_git(*git_args):
    proc = subprocess.run(
        ["git", *git_args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def resolve_base_ref(explicit_ref, head_sha):
    if explicit_ref:
        rc, out, err = run_git(
            "rev-parse", "--verify", "--end-of-options", explicit_ref
        )
        if rc != 0 or not out:
            raise ValueError(f"Invalid base_ref {explicit_ref!r}: {err}")
        return out
    for branch in ("main", "master", "origin/main", "origin/master"):
        rc, out, _ = run_git("merge-base", "HEAD", branch)
        if rc == 0 and out and out != head_sha:
            return out
    rc, out, _ = run_git("rev-parse", "--verify", "HEAD~1")
    if rc == 0 and out:
        return out
    return EMPTY_TREE_SHA


def get_diff_summary(base_ref):
    rc1, diff_stat, err1 = run_git("diff", "--stat", f"{base_ref}..HEAD")
    if rc1 != 0:
        raise RuntimeError(f"git diff --stat {base_ref}..HEAD failed: {err1}")
    rc2, changed_raw, err2 = run_git(
        "diff", "--name-only", f"{base_ref}..HEAD"
    )
    if rc2 != 0:
        raise RuntimeError(
            f"git diff --name-only {base_ref}..HEAD failed: {err2}"
        )
    changed_files = [line for line in changed_raw.splitlines() if line.strip()]
    return diff_stat, changed_files


def parse_verifier_list(value, field_name):
    if value is None:
        return []
    if not isinstance(value, list) or not all(
        isinstance(v, str) for v in value
    ):
        raise ValueError(
            f"{field_name} must be a list of verifier names, got "
            f"{type(value).__name__}"
        )
    unknown = [v for v in value if v not in KNOWN_VERIFIERS]
    if unknown:
        raise ValueError(
            f"Unknown verifier(s) in {field_name}: {unknown}. Valid: "
            f"{list(KNOWN_VERIFIERS)}"
        )
    return list(dict.fromkeys(value))


def validate_repo_relative_path(raw_path, repo_root):
    if not isinstance(raw_path, str) or not raw_path.strip():
        return None
    p = Path(raw_path)
    if p.is_absolute() or ".." in p.parts or ".git" in p.parts:
        return None
    resolved = (repo_root / p).resolve()
    try:
        resolved.relative_to(repo_root)
    except ValueError:
        return None
    return resolved.relative_to(repo_root).as_posix()


def compact_json(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False)


def _norm_worktree_path(path):
    return os.path.normcase(os.path.realpath(os.fspath(path)))


def list_linked_worktrees():
    """Return {norm_path: (raw_path, branch_or_none)} for all linked
    worktrees."""
    proc = subprocess.run(
        ["git", "worktree", "list", "--porcelain", "-z"],
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        return {}
    entries = []
    current_path = None
    current_branch = None
    for token in proc.stdout.split(b"\x00"):
        if not token:
            if current_path is not None:
                entries.append((current_path, current_branch))
                current_path = None
                current_branch = None
            continue
        text = os.fsdecode(token)
        if text.startswith("worktree "):
            if current_path is not None:
                entries.append((current_path, current_branch))
            current_path = text[len("worktree ") :]
            current_branch = None
        elif text.startswith("branch refs/heads/"):
            current_branch = text[len("branch refs/heads/") :]
    if current_path is not None:
        entries.append((current_path, current_branch))

    # Index 0 is always the main worktree; never include it.
    return {
        _norm_worktree_path(raw_path): (raw_path, branch)
        for raw_path, branch in entries[1:]
    }


def _remove_dir_long_path(path):
    """Remove a verified symlink-free directory, handling Windows MAX_PATH."""
    target = os.path.abspath(path)  # noqa: PTH100 (must not follow links)
    if sys.platform == "win32":
        target = target.replace("/", "\\")
        if not target.startswith("\\\\?\\"):
            target = "\\\\?\\" + target

    def _on_error(func, failed_path, _exc_info):
        Path(failed_path).chmod(stat.S_IWRITE)
        func(failed_path)

    if Path(target).exists():
        shutil.rmtree(target, onerror=_on_error)


def cleanup_workflow_worktrees(initial_worktrees, conversation_id):
    """Safely unlink and remove workflow worktrees created during this run."""
    if not conversation_id:
        return
    if not WORKTREE_LINKS_SCRIPT.is_file():
        log(f"Worktree cleanup skipped: missing {WORKTREE_LINKS_SCRIPT}")
        return

    conv_root = _norm_worktree_path(
        Path.home() / ".gemini" / "antigravity" / "worktrees" / conversation_id
    )
    current = list_linked_worktrees()
    candidates = []
    for norm_path, (raw_path, branch) in current.items():
        if norm_path in initial_worktrees:
            continue
        try:
            in_conv = os.path.commonpath([conv_root, norm_path]) == conv_root
        except ValueError:
            in_conv = False
        if not in_conv or norm_path == conv_root:
            continue
        if not Path(raw_path).name.startswith("workflow-"):
            continue
        candidates.append((raw_path, branch))

    if not candidates:
        return

    removed_branches = []
    for raw_path, branch in candidates:
        unlink_proc = subprocess.run(
            [sys.executable, str(WORKTREE_LINKS_SCRIPT), "unlink", raw_path],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        if unlink_proc.returncode != 0:
            log(
                f"Worktree cleanup aborted for {raw_path}: "
                f"worktree_links.py exited {unlink_proc.returncode}: "
                f"{unlink_proc.stderr.strip()}"
            )
            continue

        rc, _, err = run_git("worktree", "remove", "--force", raw_path)
        if rc != 0 and Path(raw_path).exists():
            try:
                _remove_dir_long_path(raw_path)
            except OSError as exc:
                log(f"Worktree cleanup failed for {raw_path}: {err} / {exc}")
                continue

        if branch and branch.startswith("workflow-"):
            removed_branches.append(branch)

    run_git("worktree", "prune")
    for branch in dict.fromkeys(removed_branches):
        run_git("branch", "-D", branch)
    log(f"Cleaned up {len(removed_branches)} temporary workflow worktree(s).")


BASELINE_SCHEMA = {
    "type": "object",
    "properties": {
        "passed": {"type": "boolean"},
        "commands": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "command": {"type": "string"},
                    "exit_code": {"type": "integer"},
                    "summary": {"type": "string"},
                },
                "required": ["command", "exit_code", "summary"],
            },
        },
        "failures": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["passed", "commands", "failures"],
}

ROUTER_SCHEMA = {
    "type": "object",
    "properties": {
        "selected": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "verifier": {
                        "type": "string",
                        "enum": list(KNOWN_VERIFIERS),
                    },
                    "reason": {"type": "string"},
                },
                "required": ["verifier", "reason"],
            },
        },
        "skipped": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "verifier": {
                        "type": "string",
                        "enum": list(KNOWN_VERIFIERS),
                    },
                    "reason": {"type": "string"},
                },
                "required": ["verifier", "reason"],
            },
        },
    },
    "required": ["selected", "skipped"],
}

FINDING_SCHEMA = {
    "type": "object",
    "properties": {
        "severity": {
            "type": "string",
            "enum": ["Critical", "High", "Medium", "Low"],
        },
        "title": {"type": "string"},
        "location": {"type": "string"},
        "details": {"type": "string"},
        "evidence": {"type": "string"},
        "suggested_fix": {"type": "string"},
        "is_rare_edge_case": {"type": "boolean"},
        "ok_to_ignore": {"type": "boolean"},
        "ignore_rationale": {"type": "string"},
    },
    "required": [
        "severity",
        "title",
        "location",
        "details",
        "evidence",
        "is_rare_edge_case",
        "ok_to_ignore",
        "ignore_rationale",
    ],
}

VERIFIER_SCHEMA = {
    "type": "object",
    "properties": {
        "verifier": {"type": "string", "enum": list(KNOWN_VERIFIERS)},
        "passed": {"type": "boolean"},
        "summary": {"type": "string"},
        "findings": {"type": "array", "items": FINDING_SCHEMA},
        "commands_run": {"type": "array", "items": {"type": "string"}},
        "proposed_tests": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "content": {"type": "string"},
                    "summary": {"type": "string"},
                },
                "required": ["path", "content", "summary"],
            },
        },
    },
    "required": ["verifier", "passed", "summary", "findings", "commands_run"],
}

FIXER_SCHEMA = {
    "type": "object",
    "properties": {
        "fixed": {"type": "array", "items": {"type": "string"}},
        "not_fixed": {"type": "array", "items": {"type": "string"}},
        "files_modified": {"type": "array", "items": {"type": "string"}},
        "tests_integrated": {"type": "array", "items": {"type": "string"}},
        "notes": {"type": "string"},
    },
    "required": [
        "fixed",
        "not_fixed",
        "files_modified",
        "tests_integrated",
        "notes",
    ],
}


def build_baseline_prompt(label):
    return (
        f"Run the {label} baseline gate using the "
        f"`verification-before-completion` skill.\n"
        f"1. Read `{skill_path('verification-before-completion')}`.\n"
        "2. Detect the repository's build, linter, type check, and test suite "
        "from config files.\n"
        "3. Run each applicable check fresh against the current tree (never "
        "mask exit codes with pipes).\n"
        "4. Return JSON with `passed` (true only if every required check "
        "exits 0 with 0 failures), "
        "`commands` (exact command, exit_code, 1-line summary), and "
        "`failures` (concrete error lines).\n"
        "Do not edit any files."
    )


def build_recheck_task(name, commit_1, findings):
    """Narrow task for a verifier that runs again after a fix."""
    # The re-check replaces the task, so it has to restate each verifier's
    # limits.
    rules = {
        "code-review": "You are read-only. Do not edit any files.",
        "blast-radius": "Edit no repo files. Leave the working tree clean.",
        "property-based-testing": "Add no dependencies.",
        "interrogate": (
            "Report only findings reproduced by a failing command, with the "
            "command and its output in evidence."
        ),
    }[name]
    return (
        f"This is a re-check after a fix, not a new {name} run. Do not repeat "
        f"your full check.\n"
        "1. Confirm each finding below is resolved, rerunning its evidence "
        "where it has any.\n"
        f"2. Check that the fix itself (`git diff {commit_1}`) broke "
        f"nothing.\n"
        "Report only findings that are still open or that the fix "
        "introduced.\n"
        f"{rules} The method is in `{skill_path(name)}`.\n"
        f"Findings to re-check:\n{compact_json(findings)}"
    )


def merge_recheck(before, after):
    """Keep earlier Medium/Low findings and proposed tests after a re-check."""
    kept = [
        f
        for f in before.get("findings", [])
        if f["severity"] not in ("Critical", "High")
    ]
    merged = dict(after, findings=kept + after.get("findings", []))
    if not after.get("proposed_tests"):
        merged["proposed_tests"] = before.get("proposed_tests", [])
    return merged


def has_serious_finding(result):
    """Whether a result names something a narrow re-check can look at."""
    return any(
        f["severity"] in ("Critical", "High")
        for f in result.get("findings", [])
    )


def build_verifier_prompt(
    name, base_ref, plan_summary, baseline_result, recheck=None
):
    spec_block = (
        f"\nSpec / plan summary:\n{plan_summary}\n"
        if plan_summary
        else (
            "\nNo external spec provided; verify against repo docs, "
            "docstrings, types, and git diff.\n"
        )
    )
    baseline_block = compact_json(baseline_result["commands"])

    common_footer = (
        f"\nDiff scope: `git diff {base_ref}..HEAD`\n"
        f"{spec_block}"
        f"Fresh baseline verification outputs:\n{baseline_block}\n"
        "Bucket every finding into Critical (broken/unsafe/blocking), High "
        "(major reliability/correctness win), "
        "Medium (real friction/drift), or Low (minor polish). "
        "For every finding, populate `is_rare_edge_case`, `ok_to_ignore`, and "
        "`ignore_rationale`: "
        "explicitly call out rare edge cases (`is_rare_edge_case: true`) with "
        "their exact trigger condition, "
        "and state whether the issue is okay to ignore (`ok_to_ignore` must "
        "be `false` for Critical/High correctness, "
        "security, or data-loss bugs; `true` only when impact is minor or "
        "trigger conditions are genuinely rare and low-risk) "
        "along with a concise one-line `ignore_rationale`. "
        "Set `passed` to true only when there are zero Critical and zero High "
        "findings. "
        "Never run `git push`."
    )

    if recheck:
        commit_1, findings = recheck
        return build_recheck_task(name, commit_1, findings) + common_footer

    if name == "code-review":
        return (
            f"Run an independent two-axis (Standards + Spec) code review "
            f"using `{skill_path('code-review')}`.\n"
            "You are a fresh read-only reviewer. Inspect ONLY the diff, spec, "
            "repo standards (`AGENTS.md`/`CLAUDE.md`), "
            "and baseline verification outputs. Do not edit any files.\n"
            "Check for dropped/stubbed requirements, weakened or deleted "
            "tests, correctness bugs, and standards regressions."
            + common_footer
        )

    if name == "blast-radius":
        return (
            f"Run a blast-radius check using `{skill_path('blast-radius')}`.\n"
            "Find what the diff could break outside the modified files: "
            "downstream callers, configs, schemas, "
            "CLI flags, env vars, tensor shapes, or saved checkpoints. Prove "
            "key safety facts by running real code.\n"
            "Do not edit repository files (leave the working tree clean)."
            + common_footer
        )

    if name == "property-based-testing":
        return (
            f"Run property-based testing using "
            f"`{skill_path('property-based-testing')}`.\n"
            "You are running in an isolated branch workspace.\n"
            "1. Inspect the changed pure logic, transforms, parsers, "
            "validators, or math/ML utilities.\n"
            "2. Write and execute property-based tests (using the repo's "
            "existing PBT library, or report if none is installed "
            "and write a self-contained randomized property test script "
            "without adding unapproved dependencies).\n"
            "3. Triage every failure (real code bug vs. wrong property vs. "
            "ambiguous spec) and report real bugs as Critical/High findings.\n"
            "4. For every valid, passing new/updated test file that should be "
            "kept in the main repo, include its repo-relative `path`, "
            "full `content`, and `summary` in `proposed_tests`."
            + common_footer
        )

    if name == "interrogate":
        return (
            f"Adversarially stress-test this change using "
            f"`{skill_path('interrogate')}`.\n"
            "You are running in an isolated branch workspace.\n"
            "Actively try to break the changed code: boundary values, "
            "malformed inputs, partial failures, "
            "concurrency/state corruption, auth/permission bypasses, or seam "
            "mismatches.\n"
            "CRITICAL RULE: Only report findings reproduced by a runnable "
            "failing command (include the exact reproducer command "
            "and failure output in `evidence`). Drop any un-reproduced "
            "hypotheticals." + common_footer
        )

    raise ValueError(f"Unknown verifier: {name}")


def bucket_findings(results_by_verifier):
    bucketed = {"Critical": [], "High": [], "Medium": [], "Low": []}
    for name, res in results_by_verifier.items():
        for f in res.get("findings", []):
            entry = dict(f)
            entry["verifier"] = name
            bucketed[f["severity"]].append(entry)
    return bucketed


def collect_blocking_findings(results_by_verifier):
    blocking = []
    for name, res in results_by_verifier.items():
        verifier_blocking = []
        for f in res.get("findings", []):
            if f["severity"] in ("Critical", "High"):
                item = dict(f)
                item["verifier"] = name
                verifier_blocking.append(item)
        if not res.get("passed", True) and not verifier_blocking:
            verifier_blocking.append(
                {
                    "verifier": name,
                    "severity": "High",
                    "title": (
                        f"{name} reported passed=false without Critical/High "
                        f"findings"
                    ),
                    "location": "(verifier summary)",
                    "details": res.get("summary", ""),
                    "evidence": "Verifier exited with passed=false.",
                    "is_rare_edge_case": False,
                    "ok_to_ignore": False,
                    "ignore_rationale": (
                        "Fix before merging: verifier exited with "
                        "passed=false without structured Critical/High "
                        "findings."
                    ),
                }
            )
        blocking.extend(verifier_blocking)
    return blocking


def collect_proposed_tests(results_by_verifier, repo_root):
    tests = []
    pbt = results_by_verifier.get("property-based-testing")
    if pbt:
        for t in pbt.get("proposed_tests", []):
            safe_path = validate_repo_relative_path(t.get("path"), repo_root)
            if not safe_path or not t.get("content"):
                log(f"Dropped invalid proposed_test path: {t.get('path')!r}")
                continue
            tests.append(
                {
                    "path": safe_path,
                    "content": t["content"],
                    "summary": t.get("summary", ""),
                }
            )
    return tests


def commit_fix_changes(commit_1, repo_root, fixer_result, message):
    """Commit fixer edits locally as Commit 2 (or amend Commit 2, never Commit
    1, never push)."""
    _, dirty, _ = run_git("status", "--porcelain")
    if not dirty:
        return None, None

    # Stage tracked modifications plus validated new/modified paths reported by
    # the fixer.
    rc_u, _, err_u = run_git("add", "-u")
    if rc_u != 0:
        return None, f"git add -u failed: {err_u}"

    reported_paths = list(fixer_result.get("files_modified", [])) + list(
        fixer_result.get("tests_integrated", [])
    )
    for raw_p in reported_paths:
        safe_p = validate_repo_relative_path(raw_p, repo_root)
        if safe_p and (repo_root / safe_p).exists():
            run_git("add", "--", safe_p)

    rc_cached, _, _ = run_git("diff", "--cached", "--quiet")
    if rc_cached == 0:
        return None, None

    _, current_head, _ = run_git("rev-parse", "HEAD")
    if current_head != commit_1:
        c_rc, _, c_err = run_git("commit", "--amend", "-m", message)
    else:
        c_rc, _, c_err = run_git("commit", "-m", message)
    if c_rc != 0:
        return None, f"git commit failed: {c_err}"

    _, new_head, _ = run_git("rev-parse", "HEAD")
    return new_head, None


async def main():
    initial_worktrees = set(list_linked_worktrees().keys())
    conversation_id = globals().get("CONVERSATION_ID") or ""
    try:
        await _run_workflow()
    finally:
        try:
            cleanup_workflow_worktrees(initial_worktrees, conversation_id)
        except Exception as exc:
            log(f"Worktree cleanup warning: {exc}")


async def _run_workflow():
    # ── Preflight ───────────────────────────────────────────────────────────
    phase("Preflight")
    rc_root, root_str, root_err = run_git("rev-parse", "--show-toplevel")
    if rc_root != 0 or not root_str:
        raise RuntimeError(f"Not inside a git repository: {root_err}")
    repo_root = Path(root_str).resolve()

    rc, commit_1, err = run_git("rev-parse", "HEAD")
    if rc != 0 or not commit_1:
        raise RuntimeError(
            f"Could not resolve HEAD commit (commit Commit 1 first): {err}"
        )

    _, dirty_initial, _ = run_git("status", "--porcelain")
    if dirty_initial:
        report = {
            "status": "ABORTED_DIRTY_WORKTREE",
            "commit_1": commit_1,
            "commit_2": None,
            "message": (
                "Working tree has uncommitted changes. Commit implementation "
                "as Commit 1 before running verify-fix-loop."
            ),
            "dirty_files": dirty_initial.splitlines()[:30],
        }
        print(compact_json(report))
        return

    base_ref = resolve_base_ref(args.get("base_ref"), commit_1)
    plan_summary = (args.get("plan_summary") or "").strip()
    force_verifiers = parse_verifier_list(
        args.get("force_verifiers"), "force_verifiers"
    )
    skip_verifiers = set(
        parse_verifier_list(args.get("skip_verifiers"), "skip_verifiers")
    )
    overlap = set(force_verifiers) & skip_verifiers
    if overlap:
        raise ValueError(
            f"Verifier(s) cannot be in both force_verifiers and "
            f"skip_verifiers: {sorted(overlap)}"
        )

    diff_stat, changed_files = get_diff_summary(base_ref)
    log(
        f"Commit 1: {commit_1[:10]} | base_ref: {base_ref} | changed files: "
        f"{len(changed_files)}"
    )

    commit_2 = None
    commit_error = None

    # ── Stage 1: Baseline Gate ──────────────────────────────────────────────
    phase("Stage 1: Baseline Gate")
    baseline = await agent(
        build_baseline_prompt("initial"),
        schema=BASELINE_SCHEMA,
        role="Baseline Gate",
        workspace="inherit",
    )
    log(
        f"Initial baseline passed={baseline['passed']} "
        f"({len(baseline['commands'])} command(s))"
    )

    baseline_fixed_before_review = False
    if not baseline["passed"]:
        log("Baseline failed; dispatching fixer before running reviewers.")
        base_fix = await agent(
            "The initial baseline verification gate failed on Commit 1.\n"
            f"Use `{skill_path('systematic-debugging')}` to find the root "
            f"cause and fix the failures below.\n"
            "Do not run `git commit` or `git push`.\n\n"
            f"Baseline failures:\n{compact_json(baseline)}\n",
            schema=FIXER_SCHEMA,
            role="Baseline Fixer",
            workspace="inherit",
        )
        new_c2, c_err = commit_fix_changes(
            commit_1, repo_root, base_fix, "fix: address verification findings"
        )
        if c_err:
            commit_error = c_err
        elif new_c2:
            commit_2 = new_c2
            log(
                f"Committed Stage 1 baseline fix locally as Commit 2: "
                f"{commit_2[:10]}"
            )

        baseline = await agent(
            build_baseline_prompt("post-fix"),
            schema=BASELINE_SCHEMA,
            role="Baseline Re-Check",
            workspace="inherit",
        )
        log(f"Post-fix baseline passed={baseline['passed']}")
        if not baseline["passed"]:
            if commit_2:
                run_git(
                    "commit",
                    "--amend",
                    "-m",
                    "wip: partial baseline fix (escalated)",
                )
                _, commit_2, _ = run_git("rev-parse", "HEAD")
            report = {
                "status": "ESCALATED_BASELINE_FAILED",
                "commit_1": commit_1,
                "commit_2": commit_2,
                "diff_command": f"git diff {commit_1[:10]}..{commit_2[:10]}"
                if commit_2
                else None,
                "commit_error": commit_error,
                "base_ref": base_ref,
                "baseline": baseline,
                "message": (
                    "Baseline gate still fails after 1 fix attempt; stopped "
                    "before spending tokens on reviewers."
                ),
            }
            print(compact_json(report))
            return

        baseline_fixed_before_review = True
        diff_stat, changed_files = get_diff_summary(base_ref)

    # ── Stage 2: Risk Router ────────────────────────────────────────────────
    phase("Stage 2: Risk Router")
    router_prompt = (
        "You are a fast, read-only risk router. Inspect the git diff summary "
        "and changed files below "
        "(read files only if needed to classify risk) and decide which "
        "verifiers to run.\n\n"
        "Rules:\n"
        "- ALWAYS include `code-review`.\n"
        "- Include `property-based-testing` when pure logic, transforms, "
        "parsers, validators, or math/ML utilities changed.\n"
        "- Include `blast-radius` when shared configs, schemas, public APIs, "
        "checkpoints, or multi-module interfaces changed.\n"
        "- Include `interrogate` for high-risk changes: migrations/repo "
        "merges, auth/security/permissions, "
        "concurrency/state machines, data/ML splits or persistence schemas, "
        "or large refactors (10+ files). "
        "Skip `interrogate` for small leaf features, docs, or UI tweaks.\n\n"
        f"Base ref: {base_ref}\n"
        f"Changed file count: {len(changed_files)}\n"
        f"Diff stat:\n{diff_stat or '(empty diff)'}\n\n"
        f"Changed files:\n"
        + "\n".join(changed_files[:100])
        + "\n"
        + (f"\nSpec / plan summary:\n{plan_summary}\n" if plan_summary else "")
    )

    routing = await agent(
        router_prompt,
        schema=ROUTER_SCHEMA,
        role="Risk Router",
        model="flash",
        workspace="inherit",
    )

    selected_map = {
        item["verifier"]: item["reason"] for item in routing["selected"]
    }
    skipped_map = {
        item["verifier"]: item["reason"] for item in routing["skipped"]
    }

    if (
        "code-review" not in selected_map
        and "code-review" not in skip_verifiers
    ):
        selected_map["code-review"] = (
            "Always required for non-trivial changes."
        )
        skipped_map.pop("code-review", None)

    for v in force_verifiers:
        if v not in selected_map:
            selected_map[v] = "Forced via force_verifiers override."
            skipped_map.pop(v, None)

    for v in skip_verifiers:
        if v in selected_map:
            selected_map.pop(v, None)
            skipped_map[v] = "Skipped via skip_verifiers override."

    selected_verifiers = [v for v in KNOWN_VERIFIERS if v in selected_map]
    log("Selected verifiers: " + (", ".join(selected_verifiers) or "(none)"))
    for v, reason in selected_map.items():
        log(f"  + {v}: {reason}")
    for v, reason in skipped_map.items():
        log(f"  - {v} (skipped): {reason}")

    # ── Stage 3: Parallel Verification ──────────────────────────────────────
    phase("Stage 3: Parallel Verification")

    def make_verifier_agent(name, round_tag="", recheck=None):
        ws = (
            "branch"
            if name in ("property-based-testing", "interrogate")
            else "inherit"
        )
        role_suffix = f" ({round_tag})" if round_tag else ""
        return agent(
            build_verifier_prompt(
                name, base_ref, plan_summary, baseline, recheck
            ),
            schema=VERIFIER_SCHEMA,
            role=f"{name}{role_suffix}",
            workspace=ws,
        )

    results_by_verifier = {}
    if selected_verifiers:
        initial_results = await parallel(
            selected_verifiers,
            lambda name: make_verifier_agent(name),
        )
        for name, res in zip(
            selected_verifiers, initial_results, strict=False
        ):
            res["verifier"] = name
            results_by_verifier[name] = res

    initial_findings_by_severity = bucket_findings(results_by_verifier)
    for name, res in results_by_verifier.items():
        counts = {sev: 0 for sev in ("Critical", "High", "Medium", "Low")}
        for f in res["findings"]:
            counts[f["severity"]] += 1
        log(
            f"{name}: passed={res['passed']} | "
            f"C={counts['Critical']} H={counts['High']} M={counts['Medium']} "
            f"L={counts['Low']}"
        )

    # ── Stage 4: Fix Loop (Hard Cap: 2 Rounds) ──────────────────────────────
    phase("Stage 4: Fix Loop")
    fix_history = []
    tests_already_integrated = False
    escalated = False

    for round_num in range(1, MAX_FIX_ROUNDS + 1):
        blocking = collect_blocking_findings(results_by_verifier)
        proposed_tests = (
            []
            if tests_already_integrated
            else collect_proposed_tests(results_by_verifier, repo_root)
        )
        baseline_red = not baseline["passed"]

        if not blocking and not proposed_tests and not baseline_red:
            log(
                f"No Critical/High findings, unintegrated tests, or baseline "
                f"failures before round {round_num}."
            )
            break

        failing_verifiers = sorted({f["verifier"] for f in blocking})
        log(
            f"Fix round {round_num}/{MAX_FIX_ROUNDS}: {len(blocking)} "
            f"Critical/High finding(s) "
            f"across {failing_verifiers or ['none']}, {len(proposed_tests)} "
            f"proposed test file(s), "
            f"baseline_red={baseline_red}."
        )

        open_failures = baseline["failures"] if baseline_red else []
        fixer_prompt = (
            f"You are Fixer (Round {round_num} of {MAX_FIX_ROUNDS}).\n"
            f"Use `{skill_path('systematic-debugging')}` before changing "
            f"code.\n"
            "1. Fix every Critical and High finding listed below.\n"
            "2. If baseline failures are listed below, fix them so the full "
            "baseline gate passes.\n"
            "3. If `proposed_tests` are provided, write/integrate valid "
            "passing property tests into the repo.\n"
            "4. Do NOT run `git commit` or `git push` (the orchestrator "
            "commits after your edits).\n\n"
            f"Critical & High findings to fix:\n{compact_json(blocking)}\n\n"
            f"Baseline failures to "
            f"fix:\n{compact_json(open_failures)}\n\n"
            f"Proposed property tests to "
            f"integrate:\n{compact_json(proposed_tests)}\n"
        )
        fix_res = await agent(
            fixer_prompt,
            schema=FIXER_SCHEMA,
            role=f"Fixer (Round {round_num})",
            workspace="inherit",
        )
        fix_history.append({"round": round_num, "result": fix_res})
        if proposed_tests:
            tests_already_integrated = True

        # Commit/amend Commit 2 locally BEFORE rerunning verifiers so isolated
        # `workspace="branch"` clones see the latest fixes and new test files.
        new_c2, c_err = commit_fix_changes(
            commit_1, repo_root, fix_res, "fix: address verification findings"
        )
        if c_err:
            commit_error = c_err
            log(f"Warning: {c_err}")
        elif new_c2:
            commit_2 = new_c2
            log(f"Updated local Commit 2: {commit_2[:10]}")

        baseline = await agent(
            build_baseline_prompt(f"round-{round_num}"),
            schema=BASELINE_SCHEMA,
            role=f"Baseline Gate (Round {round_num})",
            workspace="inherit",
        )
        log(f"Round {round_num} baseline passed={baseline['passed']}")

        verifiers_to_rerun = list(failing_verifiers)
        # A failure that names no serious finding is run again in full.
        narrow = {
            name
            for name in verifiers_to_rerun
            if has_serious_finding(results_by_verifier[name])
        }
        if verifiers_to_rerun:
            rerun_results = await parallel(
                verifiers_to_rerun,
                lambda name: make_verifier_agent(
                    name,
                    round_tag=f"R{round_num}",  # noqa: B023 (awaited in this round)
                    recheck=(
                        commit_1,
                        [f for f in blocking if f["verifier"] == name],  # noqa: B023 (awaited in this round)
                    )
                    if name in narrow  # noqa: B023 (awaited in this round)
                    else None,
                ),
            )
            for name, res in zip(
                verifiers_to_rerun, rerun_results, strict=False
            ):
                res["verifier"] = name
                results_by_verifier[name] = (
                    merge_recheck(results_by_verifier[name], res)
                    if name in narrow
                    else res
                )

        remaining = collect_blocking_findings(results_by_verifier)
        if not remaining and baseline["passed"]:
            log(
                f"All Critical/High findings and baseline checks resolved in "
                f"round {round_num}."
            )
            break
        if round_num == MAX_FIX_ROUNDS:
            escalated = True
            log(
                f"ESCALATING: {len(remaining)} Critical/High finding(s) "
                f"remain, "
                f"baseline passed={baseline['passed']} after {MAX_FIX_ROUNDS} "
                f"rounds."
            )

    # ── Stage 5: Finalize Commit 2 & Report (never git push) ────────────────
    phase("Stage 5: Commit & Report")
    if commit_2 and escalated:
        c_rc, _, c_err = run_git(
            "commit",
            "--amend",
            "-m",
            "wip: partial verification fixes (escalated after 2 rounds)",
        )
        if c_rc == 0:
            _, commit_2, _ = run_git("rev-parse", "HEAD")
        else:
            commit_error = f"git commit --amend failed: {c_err}"

    remaining_findings_by_severity = bucket_findings(results_by_verifier)

    summary = {
        "status": "ESCALATED"
        if escalated
        else ("PASSED" if baseline["passed"] else "BASELINE_FAILED"),
        "commit_1": commit_1,
        "commit_2": commit_2,
        "diff_command": f"git diff {commit_1[:10]}..{commit_2[:10]}"
        if commit_2
        else None,
        "commit_error": commit_error,
        "base_ref": base_ref,
        "baseline_fixed_before_review": baseline_fixed_before_review,
        "verifiers_run": selected_map,
        "verifiers_skipped": skipped_map,
        "fix_rounds_executed": len(fix_history),
        "initial_findings_by_severity": initial_findings_by_severity,
        "remaining_findings_by_severity": remaining_findings_by_severity,
        "fix_history": fix_history,
        "final_baseline": baseline,
    }

    print(compact_json(summary))


await main()
