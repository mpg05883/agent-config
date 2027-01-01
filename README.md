# Agent Config

Shared `AGENTS.md`, skills, and Linux setup script for Antigravity, Claude Code, Codex, and Grok Build CLIs. Also includes non-coding skills and custom instructions for Gemini, Claude, ChatGPT, Grok, and Perplexity Web.

> [!NOTE]
> Perplexity Computer is not supported for the coding agent setup.

## Contents

| Path | Description |
| :--- | :--- |
| `AGENTS.md` | Global rules meant for all coding agents. |
| `skills/` | Skills meant for all coding agents. Read natively by Antigravity, Codex, and Grok Build CLIs. Linked into Claude Code CLI by `setup.sh`. `skills/archify/` is a vendored third-party bundle (about 500 files, pinned in `.skill-lock.json`), so do not edit it by hand. |
| `hooks/` | Shared hook scripts for Claude Code, Antigravity and Codex. See [Agent hooks](#agent-hooks). |
| `mods/` | Claude Code mods (plugins with a hooks module), one folder each, e.g. `mods/message-queue/` (queue messages that send when the agent finishes a turn). Not linked by `setup.sh`: load one with `claude --plugin-dir <folder>` or list it in `CLAUDE_CODE_PLUGIN_DIRS`. |
| `scripts/` | Cluster-agnostic utility scripts (including `slurm_watch.py` for watching and optionally auto-debugging Slurm jobs on any Yale or Slurm HPC cluster). |
| `skills-extra/non-claude/` | Skills meant only for coding agents that are not Claude Code CLI (e.g., `declaude`). Linked into Antigravity, Codex, and Grok Build CLIs by `setup.sh` (never Claude Code CLI). |
| `skills-extra/gemini/` | Skills meant only for Antigravity (e.g., `gh-pr`). Linked into `~/.gemini/config/skills` only by `setup.sh`. |
| `web/skills/` | Skills not meant for coding tasks (e.g., literature review via web search or summarizing research papers). Version-controlled here, but not linked to coding agents by `setup.sh`. Download the skill files here and upload them to their corresponding platform (Gemini, Claude, ChatGPT, Grok, or Perplexity Web) to use them with the non-coding version of an agent. Archived platform-specific backups are in `web/skills/archive/`. |
| `web/instructions/` | Platform-specific custom instructions for non-coding agents. Version-controlled here, not linked by `setup.sh`. Copy and paste into each platform's settings. |
| `docs/` | Global reference docs that `AGENTS.md` points to (`code-style.md`, `testing.md`), plus the generated `skill-cheat-sheet.html` and `hooks.html`. |
| `notes/` | Working notes, such as `agent-mistakes.md`. The backlog lives in Linear (`backlog` skill). |
| `tests/` | Pytest tests for `scripts/` and `cli/`. Run with `bash cli/tests.sh` (all files) or `bash cli/tests.sh test_sync` (one file). |
| `cli/` | Shell entry points. `setup.sh` creates all symlinks (per-skill symlinks into `~/.claude/skills/` so Claude Code CLI-only dirs like `synced/` stay isolated), installs missing agent CLIs, and configures default `agy` git permissions. Run it when setting up your coding agents on a new cluster. `sync.sh` safely pulls the repo and relinks skills, hourly via cron. `tests.sh` runs the tests: `bash cli/tests.sh [test_file ...]`, or no argument for all of them. |

## Agent hooks

| Hook | Runs | What it does |
| :--- | :--- | :--- |
| `post_edit.py` | after an edit | Formats Python, wraps comments, reports lines over 79 characters. |
| `pre_shell.py` | before a shell command or PR tool | Denies `git commit --no-verify`, and opening a pull request until deslop has run on the current code. A pull request into `main` also waits until no committed `.md` file has "handoff" in its name. |
| `done_check.py` | when the agent stops | Runs ruff on the changed `.py` files, plus the repo's tests if it sets them. Sends failures back up to 3 times. |
| `protect_paths.py` | before an edit or shell command | Blocks changes to existing `data/` files and removal of a worktree with linked folders. Asks before data, results or checkpoints are deleted. |
| `protect_runs.py` | before a shell command | Asks before a `--real` run or a job array of more than 10 tasks. |
| `cleanup_merged.py` | at session start | Deletes merged branches and worktrees when nothing would be lost. |
| `build_hooks_page.py` | at session start | Claude Code only. Rebuilds `docs/hooks.html`. Lives in `scripts/`. |
| `publish_check.py` | when the agent stops | Claude Code only. Asks Claude to republish the cheat sheet or hooks page when it has changed. Only in a clone that has published before. |

A repo opts its tests into the done check in `pyproject.toml`:

```toml
[tool.agent-hooks]
done_test_command = "uv run pytest -q"
```

Commit checks are each repo's git hook, not an agent hook. This repo's are `.githooks/pre-commit` and `.githooks/pre-push`, which lint and test only what changed.

**Branch cleanup** deletes nothing until you turn it on. Preview a repo first:

```bash
python ~/.agents/hooks/cleanup_merged.py --preview
python ~/.agents/hooks/cleanup_merged.py --enable
```

**Install only the hooks** (keeps your own `AGENTS.md` and `CLAUDE.md`):

```bash
git clone git@github.com:mpg05883/agent-config.git ~/.agents
bash ~/.agents/cli/setup.sh --hooks-only
```

- **Codex:** trust the new hooks with `/hooks`.
- **Update:** add `--install-cron` to pull and re-register every hour. It uses cron on Linux and Task Scheduler on Windows. That runs whatever is pushed to this repo, so skip it if you want to review updates.
- **Sync log:** `~/.agents/.sync.log`.

## Adding a New Skill

- **Custom skills you create:** Always make them **model-invoked** — omit `disable-model-invocation` and write a trigger-bearing `description`.
- **Third-party / installed skills (not created by you):** Start them **user-invoked** (`disable-model-invocation: true` with a one-line human-facing `description`) so they add zero permanent context load. Upgrade to model-invoked only after using them roughly **5+ times within a week** (loose threshold — enough to prove they earn permanent context load) or when another skill needs to invoke them.
- **Check usage before promoting or pruning:** Run `python scripts/skill_usage.py --days 7` (or default `--days 30`) to inspect actual usage across Claude Code, Codex and Antigravity, and remove skills that go unused.
- **Cheat sheet:** Open `docs/skill-cheat-sheet.html` to see when to use each skill. A Claude Code `SessionStart` hook rebuilds it (`scripts/build_cheatsheet.py`). On a machine that was already set up, run `cli/setup.sh` once after pulling to register the hook. A new skill appears under "Uncategorized" until you add `category: <heading>` to its `SKILL.md` front matter (use one of the existing headings, e.g. `category: Build`). For a hand-written "use it when" line, or for a third-party skill you do not want to edit, add it to `SUMMARIES` in that script instead. Commit the regenerated `docs/skill-cheat-sheet.html` with the skill. The published artifact is a smaller copy without the skill text (`docs/skill-cheat-sheet-published.html`, not committed).
- **Hooks page:** `docs/hooks.html` is rebuilt the same way (`scripts/build_hooks_page.py`). When either page changes, `hooks/publish_check.py` asks Claude Code to republish its private claude.ai artifact.
- **Authoring rules:** See [`skills/writing-for-agents/SKILL.md`](skills/writing-for-agents/SKILL.md) and [`skills/writing-for-agents/SKILL-MECHANICS.md`](skills/writing-for-agents/SKILL-MECHANICS.md) for frontmatter, progressive disclosure, and pruning guidelines.

## Connecting GitHub on a Remote Server via SSH

To use `git` on a remote server over SSH, set up an SSH key on the server and add it to your GitHub account. Complete these steps before cloning this repo on the remote server.

1. Log on to the remote server, generate an SSH key, and print the public key. Press Enter when prompted to enter a file to save the key and when prompted to enter a passphrase:

   ```bash
   ssh-keygen -t ed25519
   cat ~/.ssh/id_ed25519.pub
   ```

2. Add the public key to your GitHub account at [GitHub → Settings → SSH and GPG keys → New SSH key](https://github.com/settings/ssh/new).

3. Test the connection. When asked if you want to continue connecting, enter `yes`. If it succeeds, GitHub will respond with `Hi <username>! You've successfully authenticated, but GitHub does not provide shell access.`:

   ```bash
   ssh -T git@github.com
   ```

   

4. Set your Git commit identity on the server:

   ```bash
   git config --global user.name "Your Name"
   git config --global user.email "you@example.com"
   ```

## Setup (Linux)

1. Clone the repo into `~/.agents`:

   ```bash
   git clone git@github.com:mpg05883/agent-config.git ~/.agents
   ```

2. Run `cli/setup.sh` to symlink `AGENTS.md`, `skills/` (per-skill symlinks into `~/.claude/skills/`), and `skills-extra/`, install missing `agy`, `claude`, `codex`, `grok`, and `gh` (GitHub) CLIs, configure `agy` CLI git permissions in `~/.gemini/antigravity-cli/settings.json`, add Claude Code deny rules (force push, hard reset, reading `~/.ssh`) to `~/.claude/settings.json` (a guardrail that matches common command spellings, not every one), and register shared hooks in `~/.gemini/config/hooks.json` and `~/.claude/settings.json`:

   ```bash
   bash ~/.agents/cli/setup.sh
   ```

   Or pass `--links-only` to create the default symlinks without installing CLIs:

   ```bash
   bash ~/.agents/cli/setup.sh --links-only
   ```

3. Restart your shell (or run `source ~/.bashrc`) to pick up any newly installed CLIs.

### Optional: newer Python for the hooks

The hooks run with whatever `python3` is on your `PATH`, and some need Python 3.10 or newer. If `python3 --version` shows something older (common on cluster login nodes), use [uv](https://docs.astral.sh/uv/) to make 3.12 your default, then rerun setup:

```bash
command -v uv || curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
uv python install 3.12 --default
hash -r; python3 --version
bash ~/.agents/cli/setup.sh
```

`python3 -m pip install` will refuse to install into this uv-managed Python, so use a venv or `uv pip` for packages. This changes `python` and `python3` for your whole account, although an active conda environment or venv can still override it. Keep `~/.local/bin` first on your `PATH` in new shells, or the hooks fall back to the older Python (this can also happen after a `module load`).

## Keeping Machines in Sync

1. Pull the latest `AGENTS.md` and shared skills manually at any time (also re-symlinks any newly added skills):

   ```bash
   bash ~/.agents/cli/sync.sh
   ```

2. To check `origin/main` and pull automatically every hour on the remote server, install the cron job once. Re-running it is safe because it replaces any earlier sync entry first:

   ```bash
   bash ~/.agents/cli/setup.sh --links-only --install-cron
   ```

   `cli/sync.sh` uses `git pull --ff-only`, skips pulling if there are uncommitted local edits, and re-runs `cli/setup.sh --links-only` only when a new commit lands.

3. Check it with `crontab -l`. Update and error logs go to `~/.agents/.sync.log`.

## Slurm Job Watcher (Grace, Bouchet, McCleary, Milgram, Misha, or Any Slurm Cluster)

`scripts/slurm_watch.py` is a cluster-agnostic, stdlib-only Python watcher that works on **any Yale CRC Slurm cluster** (Grace, Bouchet, McCleary, Milgram, Misha) or any other Slurm HPC cluster — install it once via this repo rather than duplicating it per project.

- **Zero token burn while waiting:** Checks `squeue` / `sacct` in plain Python and only invokes your headless agent CLI (`SLURM_WATCH_AGENT_CMD`, default `claude -p`) inside the job's auto-detected `WorkDir` once a job reaches `COMPLETED`, `FAILED`, `TIMEOUT`, or `OUT_OF_MEMORY`.
- **Auto-loads each repo's `AGENTS.md`:** Detects `WorkDir`, `StdOut`, `StdErr`, and cluster name from Slurm automatically.
- **Bounded `--autofix`:** Hard-capped at 2 retries and a walltime ceiling (`--max-time`, default `24:00:00`); escalates instead of resubmitting on NaN loss or divergence.

### Setup on any Slurm cluster

Notifications automatically use your `git config --global user.email` (override with `SLURM_WATCH_EMAIL` or `--email` if needed), and reports always save to `~/.slurm_watch/reports/`.

1. Run it automatically every 15 minutes via `crontab`. All flags are written out below — remove `--autofix` if you want summary emails only without auto-debugging/resubmitting:

   ```bash
   mkdir -p ~/.slurm_watch && (crontab -l 2>/dev/null | grep -v 'slurm_watch.py'; echo '*/15 * * * * mkdir -p ~/.slurm_watch && python3 ~/.agents/scripts/slurm_watch.py poll --auto --autofix --max-retries 2 --max-time 24:00:00 --ignore-partitions interactive >> ~/.slurm_watch/cron.log 2>&1') | crontab -
   ```

2. Optional manual overrides — including **smoke-run → auto-submit real job** promotion (the agent verifies the `gpu_devel` logs are clean with zero NaNs/errors before running `--promote-cmd`, then automatically watches the promoted real job):

   ```bash
   python3 ~/.agents/scripts/slurm_watch.py add <DEV_JOB_ID> --autofix --promote-cmd "sbatch cli/<exp>/run_real.sh"
   python3 ~/.agents/scripts/slurm_watch.py add <JOB_ID>               # summarize + email when done or failed
   python3 ~/.agents/scripts/slurm_watch.py add <JOB_ID> --autofix     # also debug / bump time or mem & resubmit (max 2 retries)
   python3 ~/.agents/scripts/slurm_watch.py list                       # check watched jobs
   ```
