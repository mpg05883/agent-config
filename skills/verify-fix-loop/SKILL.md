---
name: verify-fix-loop
description: Run a standalone multi-agent verify-and-fix loop for risky or large changes (the "Full" level in the Code review section of AGENTS.md), or when the user asks for it.
---

# Verify-and-Fix Loop

Orchestrates fresh, independent verification agents against a committed implementation, fixes Critical/High findings (hard cap: 2 rounds), and commits fixes separately so Commit 1 stays intact for `git diff <commit-1>..<commit-2>`.

## Prerequisites

1. Commit the implementation locally as **Commit 1** before invoking this loop (working tree must be clean; never `git push`).
2. Prepare a lean `plan_summary` (spec/requirements only — never pass implementer reasoning to reviewers).

## Execution

### Claude Code: `Workflow`

Invoke `Workflow` with `scriptPath` set to the absolute path of `scripts/verify_fix_loop.js` next to this `SKILL.md`. If `scriptPath` is rejected as unreadable, read the file and pass its contents as `script`. All `args` keys are optional:

```json
{
  "scriptPath": "<absolute-path-to-this-skill>/scripts/verify_fix_loop.js",
  "args": {
    "base_ref": "<defaults to merge-base with main/master/origin/main/origin/master, else HEAD~1>",
    "plan_summary": "<concise spec/requirements, no implementer reasoning>",
    "repo": "<repo path, only when it is not the working directory>",
    "force_verifiers": [],
    "skip_verifiers": []
  }
}
```

The loop needs a clean working tree. When it holds changes that are not yours, leave them alone and pass `repo` pointing at a local clone, then bring Commit 2 back with `git fetch <clone> <branch>` and `git cherry-pick`.

### agy: `run_workflow`

Invoke `run_workflow` with `ScriptPath` set to the absolute path of `scripts/verify_fix_loop.py` next to this `SKILL.md`:

```json
{
  "ScriptPath": "<absolute-path-to-this-skill>/scripts/verify_fix_loop.py",
  "Description": "Verify and fix implementation",
  "Args": {
    "base_ref": "<optional: defaults to merge-base with main/master/origin/main/origin/master, else HEAD~1>",
    "plan_summary": "<optional: concise spec/requirements, no implementer reasoning>",
    "force_verifiers": [],
    "skip_verifiers": []
  }
}
```

Valid verifier names for `force_verifiers` / `skip_verifiers`: `code-review`, `property-based-testing`, `blast-radius`, `interrogate`. All `Args` keys are optional — pass `{}` for defaults.

### Manual path (any agent with neither tool)

Run the same 5 stages with parallel subagents (`Agent` with `isolation: "worktree"` for writers):

1. **Stage 1 — Baseline gate:** Fresh subagent runs `verification-before-completion` (build, lint, type check, tests). If red, fix and commit locally as Commit 2, then re-check before Stage 2.
2. **Stage 2 — Risk router:** Read `git diff --stat <base_ref>..HEAD` and select verifiers:
   - Always `code-review` (read-only, diff + spec + baseline output only).
   - `property-based-testing` (isolated worktree) when pure logic, transforms, parsers, validators, or math/ML utilities changed.
   - `blast-radius` (read-only + probes) when shared configs, schemas, public APIs, checkpoints, or multi-module interfaces changed.
   - `interrogate` (isolated worktree) for high-risk changes: migrations/repo merges, auth/security/permissions, concurrency/state machines, data/ML splits or persistence schemas, or 10+ file refactors.
3. **Stage 3 — Parallel verification:** Spawn all selected verifiers in parallel; collect findings bucketed by `Critical`, `High`, `Medium`, `Low`. Re-confirm each Critical or High finding with a second command different from the one that surfaced it, and drop any that does not reproduce. For every finding, tag whether it is a **rare edge case** (with the exact trigger condition) and whether it is **OK to ignore** (`false` for Critical/High correctness, security, or data-loss bugs; `true` only when impact is minor or trigger conditions are genuinely rare and low-risk) with a one-line rationale.
4. **Stage 4 — Fix loop (max 2 rounds):** If any `Critical`/`High` findings, unintegrated valid property tests, or baseline failures exist, run a fresh fixer, commit/amend Commit 2 locally (never amending Commit 1), re-run `verification-before-completion`, and re-run only the failing verifiers, each limited to its own findings and the fix diff. Stop and escalate if Critical/High or baseline failures remain after round 2.
5. **Stage 5 — Report (never `git push`):** Preserve Commit 1 and Commit 2 locally.

## Final Report

Present the workflow result concisely:
- **Verifiers run (and why)** plus any skipped
- **All findings by severity** (`Critical`, `High`, `Medium`, `Low` — initial vs. remaining):
  - List **every initial `Critical` and `High` finding individually** (verifier, file:line, issue, and resolution) even when resolved in the fix loop.
  - For every remaining/open finding, explicitly note whether it is a **rare edge case** (with its exact trigger condition) and give a clear verdict — **`OK to ignore`** vs. **`Fix before merging`** — with a one-line reason.
- **Fixed vs. left open** (highlight any escalation after 2 rounds)
- **Commits:** Commit 1 SHA, Commit 2 SHA (if created), and `git diff <commit-1>..<commit-2>`
- **Fresh verification evidence:** Exact commands and passing exit codes from the final baseline run
