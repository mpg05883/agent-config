# Agent Config

Shared `AGENTS.md`, skills, and Linux setup script for Antigravity, Claude Code, Codex, and Grok Build CLIs. Also includes non-coding skills and custom instructions for Gemini, Claude, ChatGPT, Grok, and Perplexity Web.

> [!NOTE]
> Perplexity Computer is not supported for the coding agent setup (`AGENTS.md`, `skills/`, `setup.sh`).

## Contents

| Path | Description |
| :--- | :--- |
| `AGENTS.md` | Global rules meant for all coding agents. |
| `skills/` | Skills (`SKILL.md` folders) meant for all coding agents. Read natively by Antigravity, Codex, and Grok Build CLIs. Linked into Claude Code CLI by `setup.sh`. |
| `non-claude-skills/` | Skills (e.g. `declaude`) meant only for coding agents that are not Claude Code CLI. Linked into Antigravity, Codex, and Grok Build CLIs by `setup.sh` (never Claude Code CLI). |
| `non-coding-skills/` | Skills not meant for coding tasks (e.g., literature review via web search or summarizing research papers). Version-controlled here, but not linked to coding agents by `setup.sh`. Download the skill files here and upload them to their corresponding platform (Gemini, Claude, ChatGPT, Grok, or Perplexity Web) to use them with the non-coding version of an agent. |
| `non-coding-skills/archive/` | Archived platform-specific backups (`chatgpt/`, `claude/`, `gemini/`, `grok/`) of previous non-coding skills. Not linked by `setup.sh`. |
| `non-coding-instructions/` | Platform-specific custom instructions (`chatgpt-web.md`, `claude-web.md`, `gemini-web.md`, `grok-web.md`, `perplexity-web.md`) for non-coding agents. Version-controlled here, not linked by `setup.sh`. Copy and paste into each platform's settings. |
| `setup.sh` | Creates all symlinks (per-skill symlinks into `~/.claude/skills/` so Claude-only dirs like `synced/` stay isolated), installs missing agent CLIs, and configures default `agy` git permissions. Does **not** install the `superpowers` plugin (selected skills are vendored directly in `skills/` and tracked in `skills/SOURCES.md`). Run this when setting up your coding agents on a new cluster. |

## Connecting GitHub on a Remote Server

To use `git` on a remote server over SSH, set up an SSH key on the server and add it to your GitHub account. Complete these steps before cloning this repo on the remote server.

1. Log on to the remote server, generate an SSH key, and print the public key:

   ```bash
   ssh-keygen -t ed25519
   cat ~/.ssh/id_ed25519.pub
   ```

   Press Enter when prompted to enter a file in which to save the key, and enter a passphrase.

2. Add the public key to your GitHub account at [GitHub → Settings → SSH and GPG keys → New SSH key](https://github.com/settings/ssh/new).

3. Test the connection:

   ```bash
   ssh -T git@github.com
   ```

   When asked if you want to continue connecting, enter `yes`. If it succeeds, GitHub responds with `Hi <username>! You've successfully authenticated, but GitHub does not provide shell access.`

4. Set your Git commit identity on the server (if not already configured):

   ```bash
   git config --global user.name "Your Name"
   git config --global user.email "you@example.com"
   ```

## Setup (Linux)

1. Clone the repo into `~/.agents`:

   ```bash
   git clone git@github.com:mpg05883/agent-config.git ~/.agents
   ```

2. Run `setup.sh` to symlink `AGENTS.md`, `skills/` (per-skill symlinks into `~/.claude/skills/`), and `non-claude-skills/`, install missing `agy`, `claude`, `codex`, `gemini`, `grok`, and `gh` (GitHub) CLIs, and configure `agy` CLI git permissions in `~/.gemini/antigravity-cli/settings.json`:

   ```bash
   bash ~/.agents/setup.sh
   ```

   Or pass `--links-only` to create the default symlinks without installing CLIs:

   ```bash
   bash ~/.agents/setup.sh --links-only
   ```

3. Restart your shell (or run `source ~/.bashrc`) to pick up any newly installed CLIs.

### Keeping machines in sync

1. Pull the latest `AGENTS.md` and shared skills onto this machine so all linked agents update immediately:

   ```bash
   git -C ~/.agents pull
   ```

2. To pull automatically every day at 09:00 (server time), install a cron job once per machine. Re-running it is safe because it removes any earlier copy first:

   ```bash
   (crontab -l 2>/dev/null | grep -v 'git -C ~/.agents pull'; echo '0 9 * * * git -C ~/.agents pull --ff-only >> ~/.agents-pull.log 2>&1') | crontab -
   ```

3. Check it with `crontab -l`. Pull output goes to `~/.agents-pull.log`. Cron needs non-interactive git auth (SSH key without a passphrase, or a deploy key).
