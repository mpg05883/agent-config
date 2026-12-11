---
name: backlog-runner
description: Run the backlog's `[auto]` items in isolated subagents, one branch per item, and report what to merge.
argument-hint: "Optional: part of an item title to run only that item"
disable-model-invocation: true
---

Dispatch the backlog's `[auto]` items to subagents. Each works in its own worktree on its own branch. Nothing is pushed or merged.

1. **Pick items.** Read the backlog (resolve its path with the `backlog` skill). Take every open `[auto]` item that has no `(blocked by: ...)`. If an argument is given, keep only the item whose title matches it. If none qualify, say so and stop.
2. **Group by file.** Items that edit the same file go to one subagent, run in order, so branches never conflict. Every other item gets its own subagent. Launch the groups in parallel.
3. **Dispatch.** One `Agent` call per group with `isolation: "worktree"`. The brief holds the item line(s) verbatim, the repo path, and these rules:
   - Do exactly what the item says, nothing adjacent.
   - Run the check that proves it (the repo's tests for touched code, or the command the item names). Show its output.
   - Make one commit per item on the worktree branch, with the item title as subject and the outcome as body. Do not push. Do not touch `notes/backlog.md`.
   - Stop without committing and report `NEEDS HUMAN: <reason>` when the item needs a decision, the spec no longer matches the code, or the check fails twice.
4. **Verify.** For each report, read the branch diff (`git diff main...<branch> --stat`) and rerun the check yourself. A report without passing fresh output counts as failed.
5. **Report.** One table row per item: title, branch, files changed, check result (`passed`, `failed`, or `NEEDS HUMAN` with the reason). End with one next action: the first branch to review.
6. **After the user merges a branch**, clean up without asking: move that item to `## Done` in the backlog on `main` (one edit, from this coordinator), then remove its worktree and merged branch using the worktree cleanup in `finishing-a-development-branch` (it first checks for running jobs, unmerged commits, and linked `data/` or `checkpoints/`). For `NEEDS HUMAN` or failed items, offer to drop the `[auto]` flag and append the reason to the item.

Edge cases:

- **No git worktree support, or uncommitted changes in a file an item edits:** report it and stop. Do not stash or reset. Uncommitted changes elsewhere are fine, because worktrees start from the last commit.
- **Non-trivial branch** (new logic, or 3 or more code files): run `verify-fix-loop` on it before listing it as ready.
