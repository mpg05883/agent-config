---
name: review-experiment
description: Independently audit scientific validity, implementation, plan drift, reproducibility and reported results before launching or completing an experiment, EDA, ablation or sweep. Route Antigravity work to Claude Code and Codex or Claude Code work to Antigravity. Use also for comparisons and rechecks. The reviewer only reviews; the implementing agent then fixes High and Medium findings in a loop of at most 3 reviews.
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
  `--accept-high "High 1" --reason "Approved scope and rationale"` on recheck.
  Never waive a Critical. Never edit science or rerun from the audit.
- **Compare** registered worktrees with
  `python review.py compare NAME --stage post-run --peer OTHER_WORKTREE OTHER_NAME`.
  Repeat --peer as needed. Compare compatible routes. For different routes
  launch each independent review in parallel, then synthesize their reports,
  retaining all findings. A comparison never grants individual approval.

## Handle the result

Exit 0 means READY or CAVEATS (surface every limitation). Exit 2 means
BLOCKED. Exit 1 or a CLI error means no usable clearance.

### Review loop (both checkpoints)

At each checkpoint, run the review through the loop instead of calling the
launcher once. In Claude Code, call the Workflow tool; this instruction is
the opt-in:

`Workflow({scriptPath: "<home>/.agents/skills/review-experiment/scripts/review_loop.js", args: {name: NAME, stage: "pre-run" or "post-run", worktree: "<experiment worktree>"}})`

For post-run, add `results: "full/RUN_ID"` (or `"."` for flat exports) to the
args to select the run, as with `--results`. Within one call, the loop keeps
each recheck on the reviewed directory, or on the new one a fix reports. A later
call, like a manual `recheck`, keeps the earlier selection unless a newer
run.json has landed. New outputs without run.json are not detected, so pass
`results` for them. The
plan it protects is the registered one.

Calling the loop again after a stop continues the same count with a recheck. If
3 reviews are used up without a clean result, it stops; add `resetCount: true`
only when the user allows more. The launcher records that reset, so do not pass
it again to resume. If the Stop hook asks for a review while a loop
is running, wait for the loop. A row reads "Cleared" only when the next report
marks that finding resolved.

On hosts without the Workflow tool, follow the same rules by hand:

1. At most 3 reviews: the first review, then up to 2 fix rounds, each
   followed by a fresh `recheck`.
2. No Critical, High or Medium finding left means continue. This does not
   replace the launch, logging or `check` approvals.
3. Stop and ask the user when a review fails, any Critical appears, High or
   Medium findings remain after the third review, or it is BLOCKED for another
   reason.
4. Before each fix round, stop and ask if any fix would change the approved
   plan, question, metrics, thresholds, data or test split; needs a GPU job,
   W&B, new paid API spend or a change under data/; needs a waiver or a
   judgement call; or you think the finding is wrong.
5. Make one local commit per round. Never push, waive or edit the plan.

Waive only what the user explicitly accepted: pass `acceptHigh` and `reason`
in the args. A waiver stays bound to the text first accepted under that reason.
If a later review changes it, the loop stops. Show the user the new text, and
waive it only with their new acceptance and a new reason.

### Report to the user

Whether the loop passed or stopped, show its round table (finding, what
changed, files and commit, rerun, next review result), the latest report
path and the log path. Retain every Critical and High. For findings still
open, show the recommendation (fix and how, OK to ignore, or acceptable with
waiver), including Medium and Low, and state any disagreement beside it. A
recommendation is not approval to waive. The "what changed" text is the
fixer's description, so say if you did not verify it against the commit.

Review reports, receipts, original plan and failed attempts live in the
main checkout under `experiments/NAME/results/reviews/BRANCH/` (branch names
are URL-encoded), so removing a worktree keeps them. `python review.py path
NAME` prints the folder. Clearing results/ or `git clean -X` in the main
checkout deletes them. Records older versions saved in the git directory are
copied over when their worktree is next used; `python review.py migrate`
copies all of a repository's at once. Use --model only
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
