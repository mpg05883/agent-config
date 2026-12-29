---
name: review-experiment
description: Independently audit scientific validity, implementation, plan drift, reproducibility and reported results before launching or completing an experiment, EDA, ablation or sweep. Route Antigravity work to Claude Code and Codex or Claude Code work to Antigravity. Use also for comparisons and rechecks. Review only, no automatic fixes.
---

# Independent experiment review

This is an agent workflow hook. The implementing agent runs the launcher at the
two checkpoints without waiting for a separate review request. The launcher
selects a different CLI and provides a disposable evidence copy. Do not treat
a design discussion, individual batch exit, queue submission, or ordinary
development turn as a completed experiment. Do not launch a reviewer from
inside a reviewer.

## Register the implementation

Run from the experiment Git worktree, using Python 3.12+ and
`~/.agents/skills/review-experiment/scripts/review.py` (use
`"$HOME/.agents/skills/review-experiment/scripts/review.py"` in PowerShell).
In the examples below `review.py` denotes this absolute path and NAME is the
exact directory name under experiments/.

1. At implementation start, identify **who writes the experiment**, independent
   of who designed it, ran the last job or requested review. Run
   `python review.py register NAME --by antigravity`, substituting `codex` or
   `claude-code` for those implementers. Record the implementation host
   explicitly. Codex and Claude environment markers are fallbacks only.
   Unknown or mixed ownership needs clarification. Never infer authorship from
   the Git user. Use the same registration for rechecks.
2. Pin the approved plan **before editing it**. Defaults are
   `notes/writeups/NAME.md` and `--base main`. Override with a repo-relative
   `--plan PATH` or `--base origin/main` when appropriate. For existing work
   verify the original plan against approval history first. Registration alone
   does not establish approval. Preserve later amendments with rationale.
3. Antigravity implementations go to **Claude Code**. Both Codex and Claude Code
   implementations go to **Antigravity**. A missing CLI, access failure,
   conflicting registration, unavailable plan or invalid review is a blocker.
   Never use the implementing agent as a substitute or weaken sandbox settings.

## Mandatory checkpoints

- **Pre-run** after dev validation and before spending real compute, run
  `python review.py pre-run NAME`. Verify immediately before launch with
  `python review.py check NAME --stage pre-run`. Normal user and logging
  approvals still apply.
- **Post-run** after all jobs, downloads, tables, plots, README observations,
  and intended presentations are ready, before declaring completion, run
  `python review.py post-run NAME`. This picks the most recently written
  full run.json under results/full/*/ or results/. Prefer an explicit
  `--results full/RUN_ID` to select a particular run, or `--results .`
  for flat exports. Never substitute a smoke run. Recheck with
  `python review.py check NAME --stage post-run` before completion and PR.
  If subsequent edits or commits invalidate it, recheck the final state.
- **Recheck** with `python review.py recheck NAME --stage post-run` or
  `--stage pre-run`. Use a fresh reviewer, preserving past reports. Recheck
  changes against the original plan, including downstream artifacts.
  Only on explicit human acceptance of a named High finding, pass
  `--accept-high H1 --reason "Approved scope and rationale"` on recheck.
  Never waive a Critical. Never edit science or rerun from the audit.
- **Compare** registered worktrees with
  `python review.py compare NAME --stage post-run --peer OTHER_WORKTREE OTHER_NAME`.
  Repeat --peer as needed. Compare compatible routes. For different routes
  launch each independent review in parallel, then synthesize their reports,
  retaining all findings. A comparison never grants individual approval.

## Handle the result

Exit 0 means READY or CAVEATS (surface every limitation). Exit 2 means
BLOCKED. Exit 1 or a CLI error means no usable clearance. Present the complete
report and path, retain every Critical and High, and stop for the human before
fixes. Do not pass findings to an automatic verify-and-fix loop.
Review reports, receipts, original plan and failed attempts live under
`git rev-parse --git-path experiment-reviews`, outside checked-out files.
Preserve the history elsewhere before removing a worktree. Use --model only
to request a model supported by the designated host. Default timeout is
1,800 seconds. The newest attempt at each stage supersedes older approvals.

## Review instructions

The launcher supplies [audit.md](references/audit.md) and
[report.md](references/report.md) directly to the reviewer. The reviewer
reads both. Use independent parallel reviewers when available. Disclose
gaps rather than asserting end-to-end reproduction. Reviewers operate on
an isolated source copy and selected local outputs, without raw data,
credentials, checkpoints, private meetings, environment or Git database.
Dev evidence under results/dev is included pre-run. Nested full runs also
include shared results/figures and results/wandb. The launcher derives
column counts and floating sums for rectangular UTF-8 CSV exports with
up to 100 distinct columns. Both reviewers use read tools only. If scoring
or rendering cannot be verified from the copy, report it as unverified
and block decisions requiring that evidence. A locally resolvable top-level
git_commit, git_sha, code_commit or commit in run.json adds a launch diff.
Omitted files over 64 MiB are listed. More than 768 MiB per source or
result set blocks collection. Only use with projects authorized for the
designated agent provider. Exclusions are not automatic secret detection.
