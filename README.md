# Agent Config

Shared AGENTS.md, skills, and Linux setup script for Antigravity, Claude Code, Codex, and Grok Build.

## Contents

| Path | Description |
| :--- | :--- |
| `AGENTS.md` | Global rules shared across every agent. |
| `skills/` | Coding-agent skills (`SKILL.md` folders) meant for all coding agents (including Claude Code). Read natively by Antigravity, Codex CLI, Gemini CLI, and Grok Build. Linked into Claude Code by `setup.sh`. |
| `non-claude-skills/` | Coding-agent skills (e.g. `declaude`) meant only for coding agents that are not Claude. Linked into Gemini, Codex, and Grok Build by `setup.sh` (never Claude Code). |
| `non-coding-skills/` | General skills not meant for coding tasks (e.g., literature review via web search, paper summaries, research brainstorming, Notion notes). Version-controlled here, but not auto-discovered by coding agents or linked by `setup.sh`. |
| `setup.sh` | Linux setup script that creates all symlinks, installs missing agent CLIs, configures default `agy` git permissions, and installs the `superpowers` plugin for Claude Code (with manual install instructions for Codex CLI). Run this when setting up your coding agents on a new cluster. |

## Setup (Linux)

Clones the repo, symlinks `AGENTS.md`, `skills/`, and `non-claude-skills/`, installs missing `agy`, `claude`, `codex`, `gemini`, `grok`, and `gh` (GitHub) CLIs, configures `agy` CLI git permissions in `~/.gemini/antigravity-cli/settings.json`, and installs `superpowers`:

```bash
git clone https://github.com/mpg05883/agent-config.git ~/.agents
bash ~/.agents/setup.sh
```

Pass `--links-only` to create the default symlinks without installing CLIs or plugins:

```bash
bash ~/.agents/setup.sh --links-only
```

### Keeping machines in sync

Pulls the latest `AGENTS.md` and shared skills onto this machine so all linked agents update immediately:

```bash
git -C ~/.agents pull
```
