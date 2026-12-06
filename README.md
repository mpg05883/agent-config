# Agent Config

Shared `AGENTS.md`, skills, and Linux setup script for Antigravity, Claude Code, Codex, and Grok Build CLIs. Also includes non-coding skills and custom instructions for Gemini, Claude, ChatGPT, Grok, and Perplexity Web.

> [!NOTE]
> Perplexity Computer is not supported for the coding agent setup.

## Contents

| Path | Description |
| :--- | :--- |
| `AGENTS.md` | Global rules meant for all coding agents. |
| `skills/` | Skills meant for all coding agents. Read natively by Antigravity, Codex, and Grok Build CLIs. Linked into Claude Code CLI by `setup.sh`. |
| `hooks/` | Shared hook scripts for Antigravity and Claude Code. Registered automatically into `~/.gemini/config/hooks.json` and `~/.claude/settings.json` by `setup.sh`. |
| `non-claude-skills/` | Skills  meant only for coding agents that are not Claude Code CLI. Linked into Antigravity, Codex, and Grok Build CLIs by `setup.sh` (never Claude Code CLI). |
| `non-coding-skills/` | Skills not meant for coding tasks (e.g., literature review via web search or summarizing research papers). Version-controlled here, but not linked to coding agents by `setup.sh`. Download the skill files here and upload them to their corresponding platform (Gemini, Claude, ChatGPT, Grok, or Perplexity Web) to use them with the non-coding version of an agent. Archived platform-specific backups are in `non-coding-skills/archive/`. |
| `non-coding-instructions/` | Platform-specific custom instructions for non-coding agents. Version-controlled here, not linked by `setup.sh`. Copy and paste into each platform's settings. |
| `setup.sh` | Creates all symlinks (per-skill symlinks into `~/.claude/skills/` so Claude Code CLI-only dirs like `synced/` stay isolated), installs missing agent CLIs, and configures default `agy` git permissions. Run this when setting up your coding agents on a new cluster. |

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

2. Run `setup.sh` to symlink `AGENTS.md`, `skills/` (per-skill symlinks into `~/.claude/skills/`), and `non-claude-skills/`, install missing `agy`, `claude`, `codex`, `gemini`, `grok`, and `gh` (GitHub) CLIs, configure `agy` CLI git permissions in `~/.gemini/antigravity-cli/settings.json`, and register shared hooks in `~/.gemini/config/hooks.json` and `~/.claude/settings.json`:

   ```bash
   bash ~/.agents/setup.sh
   ```

   Or pass `--links-only` to create the default symlinks without installing CLIs:

   ```bash
   bash ~/.agents/setup.sh --links-only
   ```

3. Restart your shell (or run `source ~/.bashrc`) to pick up any newly installed CLIs.

## Keeping Machines in Sync

1. Pull the latest `AGENTS.md` and shared skills on the remote server so all linked agents update immediately:

   ```bash
   git -C ~/.agents pull
   ```

2. To pull automatically every day at 9:00 AM (server time), install a cron job once on the remote server. Re-running it is safe because it removes any earlier copy first:

   ```bash
   (crontab -l 2>/dev/null | grep -v 'git -C ~/.agents pull'; echo '0 9 * * * git -C ~/.agents pull --ff-only >> ~/.agents-pull.log 2>&1') | crontab -
   ```

3. Check it with `crontab -l`. Pull output goes to `~/.agents-pull.log`.
