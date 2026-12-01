# Agent Config

Unified global rules (`AGENTS.md`) and shared skills (`skills/`) for Antigravity, Gemini CLI, Claude Code, Codex CLI, and Grok Build.

## Contents

- `AGENTS.md` — Global rules shared across every agent.
- `skills/` — Shared Agent Skills (`SKILL.md` folders) read natively by Antigravity, Codex CLI, and Grok Build, and linked into Claude Code.
- `setup.sh` — Linux/cluster bootstrap script that creates all default symlinks and installs missing agent CLIs.

## Setup (Linux)

Clones the repo, symlinks `AGENTS.md` and `~/.claude/skills`, and installs missing `claude`, `codex`, `gemini`, and `grok` CLIs:

```bash
git clone https://github.com/mpg05883/agent-config.git ~/.agents
bash ~/.agents/setup.sh
```

Pass `--links-only` to create the default symlinks without installing CLIs:

```bash
bash ~/.agents/setup.sh --links-only
```

### Keeping machines in sync

Pulls the latest `AGENTS.md` and shared skills onto this machine so all linked agents update immediately:

```bash
git -C ~/.agents pull
```
