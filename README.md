# Agent Config

Unified global AGENTS.md, shared agent skills, and Linux bootstrap script for Antigravity, Claude Code, Codex, and Grok Build.

## Contents

- `AGENTS.md` — Global rules shared across every agent.
- `skills/` — Shared agent skills (`SKILL.md` folders) read natively by Antigravity, Codex CLI, and Grok Build, and linked into Claude Code.
- `non-claude-skills/` — Skills (`declaude`) linked only into Gemini, Codex, and Grok Build (never Claude Code).
- `setup.sh` — Linux/cluster bootstrap script that creates all symlinks, installs missing agent CLIs, configures default `agy` git permissions, and installs the `superpowers` plugin.

## Setup (Linux)

Clones the repo, symlinks `AGENTS.md`, `skills/`, and `non-claude-skills/`, installs missing `agy`, `claude`, `codex`, `gemini`, and `grok` CLIs, configures `agy` CLI git permissions in `~/.gemini/antigravity-cli/settings.json`, and installs `superpowers`:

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
