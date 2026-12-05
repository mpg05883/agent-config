---
name: using-git-worktrees
description: Ensure an isolated workspace before feature work, refactors, or plans via native worktree tools or git worktree fallback, and safely link ML .venv, .env, data/, and checkpoints/ on Windows or Linux/SSH.
---

# Using Git Worktrees

**Core principle:** Detect existing isolation first → prefer native worktree tools → fall back to `git worktree` → link ML assets safely without clobbering the main repo. Run the command block matching your current OS/shell.

## Step 0: Detect Existing Isolation (with Submodule Guard)

**Linux / macOS / SSH (bash):**
```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
SUPER=$(git rev-parse --show-superproject-working-tree 2>/dev/null)
BRANCH=$(git branch --show-current)
```

**Windows (PowerShell):**
```powershell
$rawGitDir = git rev-parse --git-dir 2>$null
$rawGitCommon = git rev-parse --git-common-dir 2>$null
$GIT_DIR = if ($rawGitDir) { (Resolve-Path -LiteralPath $rawGitDir).Path } else { $null }
$GIT_COMMON = if ($rawGitCommon) { (Resolve-Path -LiteralPath $rawGitCommon).Path } else { $null }
$SUPER = git rev-parse --show-superproject-working-tree 2>$null
$BRANCH = git branch --show-current 2>$null
```

- **Submodule guard:** If `$SUPER` is non-empty, you are in a submodule, not a worktree — treat as a normal repo.
- **Already in a linked worktree (`GIT_DIR != GIT_COMMON` and `$SUPER` empty):** Skip to Step 2. Report `<path>` and branch (or note detached HEAD will need a branch at finish time).
- **Normal checkout (`GIT_DIR == GIT_COMMON` or submodule):** Unless the user already stated their worktree preference, ask once: `"Set up an isolated worktree to protect your current branch?"` If declined, work in place and skip to Step 2.

## Step 1: Create Isolated Workspace

1. **Native worktree tool (preferred):** If the harness provides `EnterWorktree`, `WorktreeCreate`, `/worktree`, or `--worktree`, use it and skip to Step 2.
2. **Git worktree fallback:**
   - Choose directory in order: declared repo/global preference → existing `.worktrees/` → existing `worktrees/` → new `.worktrees/`.
   - Verify the worktree parent dir is ignored (`git check-ignore -q .worktrees/` — check exit code `0`, i.e. `$LASTEXITCODE -eq 0` in PowerShell, using a trailing `/` when `.worktrees` does not exist yet). If not ignored, append `/.worktrees` to `<git-common-dir>/info/exclude` (local to this repo and shared across worktrees — do not auto-commit `.gitignore` without asking).
   - Create and enter using a slugged folder name (`/` → `-` so `feat/foo` does not leave nested empty dirs): `git worktree add "<dir>/<branch-slug>" -b "<branch>"`.
   - If the sandbox blocks `git worktree add`, tell the user and work in place.

## Step 2: ML Project Setup (Link Existing Env & Assets)

Never blindly run `pip install` or `poetry install` in a new ML worktree unless `AGENTS.md` instructs it. Reuse gitignored items from the main repo root (`$MAIN_ROOT`):

- **Find `$MAIN_ROOT`:**
  - **Linux / macOS / SSH (bash):** `MAIN_ROOT=$(git worktree list --porcelain | awk '/^worktree /{print substr($0,10); exit}')`
  - **Windows (PowerShell):**
    ```powershell
    $rawMain = (git worktree list --porcelain 2>$null) | Select-String '^worktree ' | Select-Object -First 1
    $MAIN_ROOT = if ($rawMain) { (Resolve-Path -LiteralPath $rawMain.Line.Substring(9)).Path } else { $null }
    ```
- **What to link (only if present in `$MAIN_ROOT` and absent in worktree):**
  - Always link `.venv` and `.env`.
  - Link `data` and `checkpoints` **only when needed for the task** — warn that linked directories are **shared and writable** across worktrees (ensure training writes to unique run subdirs, e.g., Hydra/W&B run IDs, so concurrent worktrees never overwrite each other).
  - **Ignore guard (required before/after linking):** Trailing-slash `.gitignore` rules like `data/` fail `git check-ignore -q data` on absent dirs and do not ignore POSIX symlinks. Ensure anchored slash-less entries (`/.venv`, `/.env`, `/data`, `/checkpoints`) exist in `<git-common-dir>/info/exclude` (note: shared by every worktree of the repo), and confirm `git check-ignore -q "<item>"` exits `0` in the worktree after linking.
- **How to link:**
  - **Linux / macOS / SSH (`uname -s` is `Linux` or `Darwin` only — NEVER run `ln -s` under Windows Git Bash / MINGW / MSYS, which silently copies multi-GB dirs by default):** `ln -s "$MAIN_ROOT/<item>" "<item>"`
  - **Windows (PowerShell):** `New-Item -ItemType Junction -Path "<item>" -Target (Join-Path $MAIN_ROOT "<item>")` for directories (`.venv`, `data`, `checkpoints`) — never use `cmd /c mklink`. For `.env`, use a file symlink if elevated/Developer Mode is enabled, else `Copy-Item -LiteralPath (Join-Path $MAIN_ROOT '.env') -Destination '.env'`.
- **Editable-install guard (critical for `.venv`):** An editable install (`uv pip install -e .`) inside `$MAIN_ROOT\.venv` may silently import from `$MAIN_ROOT` instead of the worktree. Verify with `python -c "import <pkg>; print(<pkg>.__file__)"` or run with `PYTHONPATH=.` (bash) / `$env:PYTHONPATH = "."` (PowerShell).
- **Cleanup reminder:** Never `rm -rf` or `git worktree remove --force` through linked `data/` or `checkpoints/` — always follow `finishing-a-development-branch` to unlink junctions/symlinks first.

## Step 3: Verify Clean Baseline

Run the repo's fast CPU baseline check (e.g., `pytest` or smoke check). If it fails, report exact output and ask before proceeding. If it passes, report: worktree path, branch, linked items, and baseline result.
