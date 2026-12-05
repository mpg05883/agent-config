---
name: subagent-driven-development
description: Use when executing multi-step implementation plans or non-trivial multi-task engineering work in the current session (skip for trivial 1-line edits or quick single-file tweaks)
---

# Subagent-Driven Development

Execute a multi-step plan by dispatching a fresh implementer subagent per task, an independent read-only task review (spec compliance + code quality) after each task, and a broad whole-branch review at the end.

**Scope guard:** Use for multi-step plans or non-trivial implementation tasks. Skip for trivial 1-line edits, typo fixes, or quick single-file config tweaks.

**Why subagents:** Each implementer and reviewer gets an isolated, fresh context window with only what it needs. Reviewers never share the implementer's context or reasoning, preventing rubber-stamping and keeping the coordinator's context clean.

**Core principle:** Fresh subagent per task + independent read-only task review (spec + quality) + final whole-branch review (`code-review`) = high quality, fast iteration.

**Narration:** Between tool calls, narrate at most one short line — the ledger and tool results carry the record.

**Continuous execution:** Do not pause to check in between tasks unless you hit one of the four stop conditions:
1. An irreversible or destructive operation
2. A security-sensitive action
3. A side effect outside this worktree that requires confirmation (merge, push to shared branch, full SLURM/cluster training run)
4. A plan so broken that every path forward is a guess

For ordinary ambiguities or plan defects, make a clear ruling, record `Ruling: <what> — <why> — <cost if wrong>` in the ledger, and keep going.

## Platform-Agnostic Subagent Dispatch

- **Antigravity:** Use `invoke_subagent` (`self` for implementers, read-only `research` for reviewers).
- **Claude Code:** Use native subagents (general-purpose for implementers; read-only `Explore` or `Plan` for reviewers so Edit/Write tools are disabled).
- **Codex:** Use native subagents (`spawn_agent`) with read-only sandbox for reviewers.
- **CLIs without subagents (e.g., Grok Build, Gemini CLI):** Implement tasks sequentially in the current session, and for **every review gate** invoke another installed read-only CLI (`claude -p --permission-mode plan --allowedTools "Read,Grep,Glob,Bash(git diff:*),Bash(git log:*)"`, `codex exec -s read-only`, or `agy -p --mode plan`) or pause for a fresh reviewer session. **Never silently self-review.**

## Setup

1. Ensure the work happens in an isolated workspace: use `using-git-worktrees` to create one or verify the existing one. Never start multi-task implementation on `main`/`master` without explicit consent.
2. Conversation memory does not survive compaction. Track progress in a ledger file, not only in todos:
   - Run this skill's `bash scripts/sdd-workspace PLAN_FILE` by its absolute path from the working tree (or create a gitignored `.superpowers/sdd/<plan-basename>/` directory on Windows/PowerShell) to get the plan's workspace for ledger, briefs, reports, and review packages.
   - Check for `<workspace>/progress.md`. If it exists, read [references/resuming.md](references/resuming.md) first.
   - Otherwise create `<workspace>/progress.md` starting with `# SDD ledger — plan: <plan file path>`.
3. Read the plan (and spec, if named) once, note Global Constraints, and create a todo per task.
4. Before Task 1, read [references/preflight.md](references/preflight.md) and run its conflict scan.

## Model Selection

Use the least powerful model that cleanly handles each role:
- **Mechanical tasks** (isolated functions, complete spec, 1–2 files): fast/cheap tier.
- **Integration & judgment tasks** (multi-file coordination, debugging): standard tier.
- **Architecture & final whole-branch review:** most capable available model.
- **Task reviews:** mid-tier floor; scale up for subtle logic/ML math; cheap-to-mid for scoped fix re-reviews.
- **Fix-loop escalation (rounds 4–5):** at least one tier above the stuck implementer.

Always specify the model explicitly when your platform supports it.

## The Task Loop

**Small same-shape work:** If the plan lists several small edits of the same kind across files, read [references/batching.md](references/batching.md) first.

Hand artifacts over as files (brief, report, diff package) so large text stays out of the coordinator's context.

### 1. Dispatch the implementer

Record `BASE` (`git rev-parse HEAD`) before dispatching.

- Write or extract the task brief (`bash scripts/task-brief PLAN_FILE N` or write `<workspace>/task-N-brief.md` directly). The brief is the single source of requirements.
- Name the report file `<workspace>/task-N-report.md`. The implementer writes full details there (including `tdd` red/green evidence for pure/deterministic code and `verification-before-completion` evidence) and returns only status, commits, a one-line test summary, and concerns.
- Include only: (1) where the task fits, (2) brief path, (3) interfaces/decisions from prior tasks, (4) resolved ambiguities, (5) report path and no-subagents rule. Never paste accumulated session history.
- Never dispatch multiple implementation subagents in parallel on overlapping files.

Template: [implementer-prompt.md](implementer-prompt.md)

### 2. Handle the report

- **DONE:** Generate the review package (`bash scripts/review-package PLAN_FILE BASE HEAD`, or write `git log --oneline`, `git diff --stat`, and `git diff -U10` for `BASE..HEAD` to `<workspace>/review-<base7>..<head7>.md`), then dispatch the independent read-only task reviewer.
- **DONE_WITH_CONCERNS / NEEDS_CONTEXT / BLOCKED:** Read [references/handling-reports.md](references/handling-reports.md) and follow it.

### 3. Review the task (Independent Read-Only Reviewer)

Never skip the task review, and never accept a review missing either verdict (spec compliance AND task quality). Implementer self-review never replaces independent review.

- Pass the reviewer three paths: brief file, report file, and diff package — plus verbatim Global Constraints.
- Never pre-judge findings ("do not flag X"). Let the reviewer raise issues and adjudicate in the fix loop.
- If the reviewer reports `⚠️ Cannot verify from diff`, read [references/cannot-verify.md](references/cannot-verify.md) before marking complete.

Template: [task-reviewer-prompt.md](task-reviewer-prompt.md)

### 4. The fix loop

Triggers on spec ❌, any Critical or Important finding, or a confirmed ⚠️ gap. Read [references/fix-loop.md](references/fix-loop.md) before every round (it holds the round cap, circuit breaker, and ledger format). Use [re-review-prompt.md](re-review-prompt.md) for scoped re-reviews.

### 5. Complete the task

When the review is clean (or open findings are parked with a ruling at the cap), append to `<workspace>/progress.md`:
- `Task <N>: complete (commits <base7>..<head7>, review clean)`
- `Task <N>: complete (commits <base7>..<head7>, <K> parked)`

Mark the todo complete and continue to the next task.

## Final Review & Finish

When every task is complete, read [references/final-review.md](references/final-review.md) and follow it: run a broad whole-branch review (using `code-review`), apply at most one fix wave, delete the plan's scratch workspace once clean, and hand off to `finishing-a-development-branch`.

## Common Rationalizations

| Excuse | Reality |
|--------|---------|
| "Close enough on spec compliance" | Spec gap = not done. Fix or adjudicate at the cap. |
| "I'll fix it myself, dispatching is overhead" | Controller edits pollute context and skip independent review. |
| "The fix was small, skip re-review" | Unreviewed fixes introduce regressions. Every fix round gets a scoped re-review. |
| "No subagent tool here, I'll review it myself" | Never silently self-review. Invoke another installed read-only CLI or pause for a fresh session. |
| "Ledger bookkeeping is overhead" | The ledger survives compaction and prevents re-running completed tasks. |
