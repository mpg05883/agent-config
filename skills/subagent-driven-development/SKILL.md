---
name: subagent-driven-development
description: Execute a multi-step implementation plan with fresh implementer subagents, independent read-only task reviews, a progress ledger, and a final whole-branch code-review.
disable-model-invocation: true
---

# Subagent-Driven Development

Execute a multi-step plan by dispatching a fresh implementer subagent per task, an independent read-only task review after each task, and a whole-branch `code-review` at the end. Skip for trivial 1-line edits or quick single-file tweaks.

**Why:** Fresh contexts keep implementers focused and prevent reviewers from rubber-stamping their own assumptions. Hand artifacts over via files so large diffs/reports stay out of the coordinator's context.

**Pause vs. proceed:**
- **Ask the user** (one short clarifying question, per `AGENTS.md`) on real ambiguity, architectural trade-offs, irreversible/destructive actions, security-sensitive changes, or side effects outside the worktree (merge, push, full cluster training run).
- **Proceed without pausing** on minor reversible implementation details; log `Ruling: <what> — <why> — <cost if wrong>` in `progress.md` and surface all rulings in the final handback.

## Setup

1. **Isolated workspace:** Follow `using-git-worktrees` before multi-task implementation (never work directly on `main`/`master` without explicit consent).
2. **Scratch ledger:** Ensure `/.audit` is listed in `<git-common-dir>/info/exclude` (so scratch files are never committed or block `git worktree remove`), then create `.audit/sdd/<plan-slug>/` with `progress.md` starting with `# SDD ledger — <plan>`. If `progress.md` already exists, read it first and resume from the first incomplete task.
3. **Plan & batching:** Read the plan once, note Global Constraints, and create a todo per task. Batch small same-shape edits across files into one implementer dispatch instead of spawning one agent per file.
4. **Parallelism:** Only dispatch implementers in parallel when their target files are strictly disjoint (per `AGENTS.md` Parallel subagents).

## Task Loop

For each task `N`:

1. **Dispatch implementer** ([implementer-prompt.md](implementer-prompt.md)):
   - Record `BASE` (`git rev-parse HEAD`).
   - Write the task's requirements to `.audit/sdd/<plan-slug>/task-N-brief.md` and set report path to `task-N-report.md`.
   - Pass only: where the task fits, brief path, relevant interfaces/decisions from prior tasks, and report path. Never paste accumulated session history.
   - If the implementer returns `BLOCKED` or `NEEDS_CONTEXT`, resolve the blocker (or ask the user) before retrying.

2. **Review the task** ([task-reviewer-prompt.md](task-reviewer-prompt.md)):
   - Dispatch an independent **read-only** reviewer (see `code-review` for platform-agnostic dispatch and cross-CLI fallback — never silently self-review).
   - Pass brief path, report path, `BASE..HEAD` range, and Global Constraints. Never pre-judge findings ("do not flag X").

3. **Fix loop (max 2 rounds):**
   - If the review has a spec ❌, any Critical/High finding, or an unverified `⚠️` gap, resume/dispatch an implementer with the findings, then run a scoped re-review over the fix range.
   - If issues remain after 2 fix rounds, **stop and report** the unresolved findings honestly to the user (never let a round cap imply readiness).

4. **Record completion:** Append `Task <N>: complete (<base7>..<head7>, review clean)` (or note unresolved findings) to `.audit/sdd/<plan-slug>/progress.md` and mark the todo done.

## Final Review & Finish

1. Run a whole-branch `code-review` (two parallel read-only subagents: Standards + Spec) from `merge-base..HEAD`.
2. If findings appear, dispatch one consolidated fix subagent and one scoped re-review. Report any remaining unresolved findings explicitly.
3. Surface every `Ruling:` line from `progress.md` under **Rulings I made** in your handback.
4. Delete **only** the SDD scratch directory `.audit/sdd/<plan-slug>/` once clean (never delete the git worktree here).
5. Hand off to `finishing-a-development-branch` for merge/PR and safe worktree cleanup.
