---
name: pr-ci-loop
description: Open (or reuse) a GitHub PR, watch CI checks via Python stdlib (no Windows `gh` TLS proxy errors), fetch failing job logs, and run a fresh-agent fix-and-recheck loop capped at 2 rounds. Never auto-merges or pushes to main.
---

# PR + CI Watch & Fix Loop

Automates the post-commit PR lifecycle on a feature branch: pushes the branch, opens (or reuses) a GitHub PR (draft by default), watches GitHub Actions CI checks, and — if CI fails on a real code/test/lint bug — spawns a fresh fixer agent (hard cap: 2 rounds) to patch, verify locally, commit, push, and re-watch CI.

## Prerequisites

1. You must be on a feature branch (refuses to run on `main` or `master`).
2. Working tree must be clean (commit all changes first).
3. GitHub auth must be available via `GH_TOKEN`, `GITHUB_TOKEN`, or `gh auth token`.

## Execution

### Primary path (`run_workflow` in agy, or `Workflow` in Claude Code)

Invoke `run_workflow` (agy) or `Workflow` (Claude Code; pass the same path as `scriptPath` and the `Args` object as `args`, keys in lowercase) with `ScriptPath` set to the absolute path of `scripts/pr_ci_loop.py` next to this `SKILL.md`:

```json
{
  "ScriptPath": "<absolute-path-to-this-skill>/scripts/pr_ci_loop.py",
  "Description": "Open PR, watch CI, and fix failing checks",
  "Args": {
    "pr_number": null,
    "title": null,
    "base": "main",
    "ready": false,
    "timeout": 600,
    "max_fix_rounds": 2,
    "repo": null
  }
}
```

All `Args` keys are optional — pass `{}` for defaults:
- **`ready: false` (default):** Opens new PRs as **draft** so repos with auto-merge workflows do not merge before you review. Pass `ready: true` only when the user explicitly asks for a non-draft PR.
- **`max_fix_rounds`:** Hard-capped at `2`.
- **Never merges:** Stops once CI is green (or escalates after 2 failed rounds or on infra/runner flakes).

### Manual fallback (without `run_workflow` or `Workflow`)

1. Push the feature branch (`git push -u origin <branch>`).
2. Create or locate the PR via `gh-pr` (`gh_pr.py create` — draft by default).
3. Watch checks via `gh_pr.py checks <number> --watch`.
4. If red, inspect failing job logs, fix real code/test failures in a fresh subagent with `verification-before-completion`, commit + push (max 2 rounds), and re-watch. Stop and escalate on infra flakes or if still red after round 2.

## Final Report

Present the workflow JSON result concisely:
- **PR:** `#<number>` and URL (draft vs. ready)
- **Final CI status:** `GREEN`, `ESCALATED`, `INFRA_FLAKE`, or `TIMEOUT`, with per-check conclusions
- **Fix rounds run:** Commits pushed during fix rounds and what each fixed
- **Next action:** Exact failing log excerpt if escalated, or confirmation the PR is ready for review/merge
