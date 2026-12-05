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
2. **Scratch ledger:** Ensure `/.audit` is listed in `<git-common-dir>/info/exclude` (create `info/` first if missing; append as UTF-8 without BOM, never PowerShell 5.1 `>>`). Note: ignoring `.audit` prevents untracked-file blocks, which also means `git worktree remove` will delete `.audit` without warning when the worktree is removed. Create `.audit/sdd/<plan-slug>/` with `progress.md` starting with `# SDD ledger — <plan>`. If `progress.md` already exists, read it first and resume from the first incomplete task.
3. **Plan & batching:** Read the plan once, note Global Constraints, and create a todo per task. Batch small same-shape edits across files into one implementer dispatch instead of spawning one agent per file.
4. **Parallelism:** Only dispatch implementers in parallel when their target files are strictly disjoint (per `AGENTS.md` Parallel subagents). Parallel writers MUST either run in isolated worktrees (one worktree per parallel writer, recording explicit `BASE..HEAD` SHAs and integrating serially into the feature branch) OR, if sharing one checkout, leave staging/commits to the coordinator with explicit path ownership (never run concurrent `git commit` in one worktree).

## Task Loop

For each task `N`:

1. **Dispatch implementer** ([implementer-prompt.md](implementer-prompt.md)):
   - Record `BASE` (`git rev-parse HEAD`) for that task's worktree (or before the coordinator commits a shared-worktree batch).
   - Write the task's requirements to `.audit/sdd/<plan-slug>/task-N-brief.md` and set report path to `task-N-report.md`.
   - Pass only: where the task fits, brief path, relevant interfaces/decisions from prior tasks, explicit owned paths (and commit mode if in a shared-worktree parallel batch), and report path. Never paste accumulated session history.
   - For parallel worktrees, integrate each task's `BASE..HEAD` commits serially into the feature branch; for a shared checkout, the coordinator stages and commits each task's owned paths serially.
   - If the implementer returns `BLOCKED` or `NEEDS_CONTEXT`, resolve the blocker (or ask the user) before retrying.

2. **Review the task** ([task-reviewer-prompt.md](task-reviewer-prompt.md)):
   - Dispatch an independent **read-only** reviewer (see `code-review` for platform-agnostic dispatch and cross-CLI fallback — never silently self-review).
   - Pass ONLY the task brief path, `BASE..HEAD` diff range, Global Constraints, and **raw verification command output** (extracted from the implementer's report). NEVER pass the implementer's narrative reasoning or self-rationalization, and never pre-judge findings ("do not flag X").

3. **Fix loop (max 2 rounds):**
   - If the review has a spec ❌, any Critical/High finding, or an unverified `⚠️` gap, resume/dispatch an implementer with the findings, then re-review the **cumulative task diff** (`BASE..HEAD`, not just the fix commit) with every unresolved finding carried forward before marking `review clean`.
   - If issues remain after 2 fix rounds, **stop and report** the unresolved findings honestly to the user (never let a round cap imply readiness).

4. **Record completion:** Append `Task <N>: complete (<base7>..<head7>, review clean)` (or note unresolved findings) to `.audit/sdd/<plan-slug>/progress.md` and mark the todo done.

## Final Review & Finish

1. Run a whole-branch `code-review` (two parallel read-only subagents: Standards + Spec) from `merge-base..HEAD`.
2. If findings appear, dispatch one consolidated fix subagent and one scoped re-review. Report any remaining unresolved findings explicitly.
3. Surface every `Ruling:` line from `progress.md` under **Rulings I made** in your handback.
4. Leave `.audit/sdd/<plan-slug>/` archived in `.audit/` (for `recall`) or ask the user before deleting it — never silently delete it, and never delete the git worktree here.
5. Hand off to `finishing-a-development-branch` for merge/PR and safe worktree cleanup.
