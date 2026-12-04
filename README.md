# Agent Config

Shared AGENTS.md, skills, and Linux setup script for Antigravity, Claude Code, Codex, and Grok Build.

## Contents

| Path | Description |
| :--- | :--- |
| `AGENTS.md` | Global rules shared across every agent. |
| `skills/` | Coding-agent skills (`SKILL.md` folders) meant for all coding agents (including Claude Code). Read natively by Antigravity, Antigravity CLI, Codex CLI, and Grok Build. Linked into Claude Code by `setup.sh`. |
| `non-claude-skills/` | Coding-agent skills (e.g. `declaude`) meant only for coding agents that are not Claude Code. Linked into Antigravity, Codex, and Grok Build by `setup.sh` (never Claude Code). |
| `non-coding-skills/` | General skills not meant for coding tasks (e.g., literature review via web search, paper summaries, research brainstorming, Notion notes). Version-controlled here, but not auto-discovered by coding agents or linked by `setup.sh`. Download the skill files here and upload them to their corresponding platform to use them with the non-coding version of an agent. |
| `setup.sh` | Linux setup script that creates all symlinks, installs missing agent CLIs, configures default `agy` git permissions, and installs the `superpowers` plugin for Claude Code (with manual install instructions for Codex CLI). Run this when setting up your coding agents on a new cluster. |

## Connecting GitHub on a Remote Server

To use `git` on a remote server over SSH, set up an SSH key on the server and add it to your GitHub account. Complete this section first before cloning this repo on the remote server.

1. Log on to the remote server, generate an SSH key, and print the public key:

   ```bash
   ssh-keygen -t ed25519 -C "remote-server"
   cat ~/.ssh/id_ed25519.pub
   ```

2. Add the public key at [GitHub → Settings → SSH and GPG keys → New SSH key](https://github.com/settings/ssh/new).

3. Test the connection:

   ```bash
   ssh -T git@github.com
   ```

   If it succeeds, GitHub responds with `Hi <username>! You've successfully authenticated, but GitHub does not provide shell access.`

4. Set your Git commit identity on the server (if not already configured):

   ```bash
   git config --global user.name "Your Name"
   git config --global user.email "you@example.com"
   ```

5. If this repo was cloned via HTTPS, switch its remote to SSH:

   ```bash
   git -C ~/.agents remote set-url origin git@github.com:mpg05883/agent-config.git
   ```

## Setup (Linux)

1. Clone the repo into `~/.agents`:

   ```bash
   git clone git@github.com:mpg05883/agent-config.git ~/.agents
   ```

2. Run `setup.sh` to symlink `AGENTS.md`, `skills/`, and `non-claude-skills/`, install missing `agy`, `claude`, `codex`, `gemini`, `grok`, and `gh` (GitHub) CLIs, configure `agy` CLI git permissions in `~/.gemini/antigravity-cli/settings.json`, and install the `superpowers` plugin for Claude Code (with manual install instructions printed for Codex CLI):

   ```bash
   bash ~/.agents/setup.sh
   ```

   Or pass `--links-only` to create the default symlinks without installing CLIs or plugins:

   ```bash
   bash ~/.agents/setup.sh --links-only
   ```

3. Restart your shell (or run `source ~/.bashrc`) to pick up any newly installed CLIs.

### Keeping machines in sync

Pulls the latest `AGENTS.md` and shared skills onto this machine so all linked agents update immediately:

```bash
git -C ~/.agents pull
```
