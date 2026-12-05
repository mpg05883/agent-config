---
name: using-git-worktrees
description: Use when starting feature work or refactors that need isolation from the current workspace or before executing implementation plans - ensures an isolated workspace exists via native tools or git worktree fallback, and safely links the main repo's uv .venv, .env, data/, and checkpoints/
---

# Using Git Worktrees

## Overview

Ensure work happens in an isolated workspace. Prefer your platform's native worktree tools. Fall back to manual git worktrees only when no native tool is available.

**Core principle:** Detect existing isolation first. Then use native tools. Then fall back to git. Never fight the harness, and never clobber an existing ML/uv environment.

## Step 0: Detect Existing Isolation

**Before creating anything, check if you are already in an isolated workspace.**

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
BRANCH=$(git branch --show-current)
```

**Submodule guard:** `GIT_DIR != GIT_COMMON` is also true inside git submodules. Before concluding "already in a worktree," verify you are not in a submodule:

```bash
# If this returns a path, you're in a submodule, not a worktree — treat as normal repo
git rev-parse --show-superproject-working-tree 2>/dev/null
```

**If `GIT_DIR != GIT_COMMON` (and not a submodule):** You are already in a linked worktree. Skip to Step 2 (Project Setup). Do NOT create another worktree.

Report with branch state:
- On a branch: "Already in isolated workspace at `<path>` on branch `<name>`."
- Detached HEAD: "Already in isolated workspace at `<path>` (detached HEAD, externally managed). Branch creation needed at finish time."

**If `GIT_DIR == GIT_COMMON` (or in a submodule):** You are in a normal repo checkout.

Has the user already indicated their worktree preference in your instructions? If not, ask for consent before creating a worktree:

> "Would you like me to set up an isolated worktree? It protects your current branch from changes."

Honor any existing declared preference without asking. If the user declines consent, work in place and skip to Step 2.

## Step 1: Create Isolated Workspace

**Try these two mechanisms in order.**

### 1a. Native Worktree Tools (preferred)

If your platform provides a native worktree tool (`EnterWorktree`, `WorktreeCreate`, `/worktree`, `--worktree`), use it and skip to Step 2. Native tools handle directory placement, branch creation, and cleanup automatically.

Only proceed to Step 1b if no native worktree tool is available.

### 1b. Git Worktree Fallback

#### Directory Selection

Follow this priority order:
1. Check repo/global instructions for a declared worktree directory preference.
2. Check for an existing project-local directory (`.worktrees` wins over `worktrees`).
3. Otherwise default to `.worktrees/` at the project root.

#### Safety Verification (project-local directories only)

**MUST verify directory is ignored before creating worktree:**

```bash
git check-ignore -q .worktrees 2>/dev/null || git check-ignore -q worktrees 2>/dev/null
```

If NOT ignored: add to `.gitignore`, commit that change, then proceed.

#### Create the Worktree

```bash
path="$LOCATION/$BRANCH_NAME"
git worktree add "$path" -b "$BRANCH_NAME"
cd "$path"
```

**Sandbox fallback:** If `git worktree add` fails with a permission error (sandbox denial), tell the user the sandbox blocked worktree creation and work in the current directory instead.

## Step 2: ML Project Setup (Link Existing Env & Assets)

**Never blindly run `pip install` or `poetry install`** in a new ML worktree unless the repo's `AGENTS.md` explicitly instructs it. Instead, reuse the main repo's gitignored environment and assets:

1. **Find the main worktree root:**
   ```bash
   MAIN_ROOT=$(git worktree list --porcelain | awk '/^worktree /{print substr($0,10); exit}')
   ```
2. **Link gitignored items if they exist in `$MAIN_ROOT` and do not already exist in the worktree:**
   - **Directories:** `.venv`, `data`, `checkpoints`
   - **File:** `.env`
   - **Before linking any item**, confirm it is gitignored (`git check-ignore -q <item>`) so you never dirty `git status` or risk committing linked data/secrets.
   - **On Linux / macOS / cluster:** use `ln -s "$MAIN_ROOT/<item>" "<item>"`.
   - **On Windows:** use directory junctions (`cmd /c mklink /J "<item>" "<MAIN_ROOT>\<item>"`) for `.venv`, `data`, `checkpoints`, and `ln -s` or `Copy-Item` fallback for `.env` if file symlinks require elevation.
3. **Editable-install guard (critical for `.venv`):**
   - If the repo is installed editable in `.venv` (`uv pip install -e .`), `import <pkg>` inside the worktree may silently import from `$MAIN_ROOT` instead of the worktree!
   - Verify with `python -c "import <pkg>; print(<pkg>.__file__)"` (when applicable) or run commands with `PYTHONPATH=.` so tests and scripts always execute the worktree's code.
4. **Shared `checkpoints/` safety check:**
   - Warn if training writes to fixed checkpoint paths rather than unique run subdirs (e.g., Hydra/W&B run IDs), so concurrent worktrees cannot overwrite each other's checkpoints.
   - When cleaning up a worktree later, **never `rm -rf` through symlinks** — remove the symlink itself (`rm` / `rmdir` on Windows junction) or use `git worktree remove` so main repo `data/` and `checkpoints/` are never deleted.

## Step 3: Verify Clean Baseline

Run the repo's fast CPU baseline check (from `AGENTS.md`, e.g., `pytest` or fast smoke test):

- **If checks fail:** Report failures with exact output and ask whether to proceed or investigate.
- **If checks pass:** Report ready:
  ```
  Worktree ready at <full-path> (branch: <name>)
  Linked from main: <list of linked items>
  Baseline check: <command> — <result>
  ```

## Quick Reference

| Situation | Action |
|-----------|--------|
| Already in linked worktree | Skip creation (Step 0) |
| In a submodule | Treat as normal repo (Step 0 guard) |
| Native worktree tool available | Use it (Step 1a) |
| `.worktrees/` not gitignored | Add to `.gitignore` + commit first |
| `.venv`, `.env`, `data/`, `checkpoints/` in main repo | Link if gitignored (Step 2) |
| Editable install points to main repo | Run with `PYTHONPATH=.` or verify `pkg.__file__` |
| Removing worktree later | Unlink junctions/symlinks safely — never `rm -rf` targets |
