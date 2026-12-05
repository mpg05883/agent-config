---
name: finishing-a-development-branch
description: Use when implementation is complete, all tests pass, and you need to decide how to integrate the work and safely clean up any worktree
---

# Finishing a Development Branch

## Overview

**Core principle:** Verify tests (`verification-before-completion`) → Detect environment → Present options → Execute choice → Safely clean up worktree.

## Step 1: Verify Tests

Follow `verification-before-completion`: run the project's full test suite or fast verification suite (`pytest` / smoke check / `npm test` / etc.) and read the fresh output.

**If tests fail**, report the failures and stop — the menu comes after a green suite:

```
Tests failing (<N> failures). Must fix before completing:

[Show failures]
```

**If tests pass:** continue to Step 2.

## Step 2: Detect Environment

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
# Capture now, while still inside the workspace — Step 5 changes directory
# before cleanup (Step 6) needs this value
WORKTREE_PATH=$(git rev-parse --show-toplevel)
```

This determines which menu to show and how cleanup works:

| State | Menu | Cleanup |
|-------|------|---------|
| `GIT_DIR == GIT_COMMON` (normal repo) | Standard 3 options | No worktree to clean up |
| `GIT_DIR != GIT_COMMON`, named branch | Standard 3 options | Provenance-based (see Step 6) |
| `GIT_DIR != GIT_COMMON`, detached HEAD | Reduced 2 options (no merge) | Externally managed — leave in place |

## Step 3: Determine Base Branch

The base branch is whatever this work forked from — usually named in the plan, the conversation, or the branch's upstream. If it is not already known, ask: "This branch split from `<your best guess>` — is that correct?"
Confirm before merging: merging into the wrong base is expensive to undo.

## Step 4: Present Options

**Normal repo and named-branch worktree — present exactly these 3 options:**

```
Implementation complete. What would you like to do?

1. Merge back to <base-branch> locally
2. Push and create a Pull Request
3. Keep the branch as-is (I'll handle it later)

Which option?
```

**Detached HEAD — present exactly these 2 options:**

```
Implementation complete. You're on a detached HEAD (externally managed workspace).

1. Push as new branch and create a Pull Request
2. Keep as-is (I'll handle it later)

Which option?
```

Present the menu concisely and wait for the user's answer. Discarding the work happens only in response to an explicit request to discard.

## Step 5: Execute Choice

### Option 1: Merge Locally

```bash
# Get main repo root for CWD safety
MAIN_ROOT=$(git -C "$(git rev-parse --git-common-dir)/.." rev-parse --show-toplevel)
cd "$MAIN_ROOT"

# Merge first — verify success before removing anything
git checkout <base-branch>
git pull
git merge <feature-branch>

# Verify tests on merged result (verification-before-completion)
<test command>
```

If tests fail on the merged result: stop, leave the worktree and branch in place, and investigate — nothing has been pushed, so the merge is local and recoverable.

Once the merged result is green: clean up the worktree (Step 6), then delete the branch:

```bash
git branch -d <feature-branch>
```

### Option 2: Push and Create PR

```bash
git push -u origin <feature-branch>
# From a detached HEAD, name the new branch on the remote:
# git push origin HEAD:refs/heads/<new-branch>
```

Create the pull request against `<base-branch>` with `gh pr create` (if available) or report the remote URL. Keep the worktree so PR feedback can be addressed there.

### Option 3: Keep As-Is

Report: "Keeping branch `<name>`. Worktree preserved at `<path>`."

### If the user explicitly asks to discard the work

Confirm first:

```
This will permanently delete:
- Branch <name>
- All commits: <commit-list>
- Worktree at <path>

Type 'discard' to confirm.
```

Wait for that exact confirmation. When it arrives:

```bash
MAIN_ROOT=$(git -C "$(git rev-parse --git-common-dir)/.." rev-parse --show-toplevel)
cd "$MAIN_ROOT"
```

Then run Step 6 (including the ML safety checks) and force-delete the branch (`git branch -D <feature-branch>`).

## Step 6: Cleanup Workspace (with ML Worktree Safety Checks)

**Runs for Option 1 and confirmed discards.** Options 2 and 3 always preserve the worktree. Always run from `$MAIN_ROOT` (outside `$WORKTREE_PATH`), using `GIT_DIR`/`GIT_COMMON`/`WORKTREE_PATH` captured in Step 2.

**If `GIT_DIR == GIT_COMMON`:** Normal repo, no worktree to clean up. Done.

**If `WORKTREE_PATH` is under `.worktrees/` or `worktrees/`** (created via `using-git-worktrees`):

### Mandatory ML Safety Checks Before Removal

1. **Check for active training / SLURM jobs:** Warn and pause if any running local training process or SLURM job (`squeue -u $USER` on clusters) uses `$WORKTREE_PATH` as its working directory or script path.
2. **Check for unmerged commits:** Unless this is a confirmed `discard`, verify `git log <base-branch>..<feature-branch> --oneline` is empty before removing.
3. **Safely unlink symlinks/junctions FIRST (never `rm -rf` through symlinks):**
   Before running `git worktree remove`, check for linked `.venv`, `.env`, `data`, and `checkpoints` inside `$WORKTREE_PATH` (created by `using-git-worktrees`):
   - **Linux / macOS / cluster:** remove only the symlink (`[ -L "$WORKTREE_PATH/<item>" ] && rm "$WORKTREE_PATH/<item>"`).
   - **Windows:** remove directory junctions safely with `cmd /c rmdir "$WORKTREE_PATH\<item>"` (which deletes the junction without touching the target) and remove `.env` symlink/copy without following targets.
   - **NEVER** run `rm -rf` on a symlinked `data/` or `checkpoints/` directory.
4. **Remove the worktree cleanly:**
   ```bash
   git worktree remove "$WORKTREE_PATH"
   git worktree prune
   ```

**If removal is refused** (`contains modified or untracked files`): never `--force` on your own initiative. Show `git -C "$WORKTREE_PATH" status --porcelain -uall` and ask the user whether to:
1. Commit them to `<branch>` before cleanup
2. Move them into `<main repo root>`
3. Delete them (unrecoverable)

**Otherwise (host-managed workspace):** Leave the workspace in place or use the platform's native workspace-exit tool.

## Quick Reference

| Option | Merge | Push | Keep Worktree | Cleanup Branch |
|--------|-------|------|---------------|----------------|
| 1. Merge locally | yes | - | - | yes |
| 2. Create PR | - | yes | yes | - |
| 3. Keep as-is | - | - | yes | - |
| Discard (explicit `discard` only) | - | - | - | yes (force) |
