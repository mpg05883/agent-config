# Agent Config (`~/.agents`)

Unified global rules (`AGENTS.md`) and shared skills (`skills/`) for Antigravity, Gemini CLI, Claude Code, Codex CLI, and Grok Build.

## Contents

- `AGENTS.md` — Global rules symlinked to every agent.
- `skills/` — Shared Agent Skills (`SKILL.md` folders) read natively by Antigravity, Gemini CLI, Codex CLI, and Grok Build, and symlinked/junctioned into Claude Code.
- `setup.sh` — Linux/cluster bootstrap script that creates all symlinks and installs missing agent CLIs.

## Setup

### Quick setup (Linux / remote cluster)

Clone the repo and run `setup.sh` to create all symlinks and install the `claude`, `codex`, `gemini`, and `grok` CLIs:

```bash
git clone git@github.com:<your-user>/<your-repo>.git ~/.agents
bash ~/.agents/setup.sh
```

*(Pass `--links-only` to create symlinks without installing CLIs: `bash ~/.agents/setup.sh --links-only`.)*

### Manual symlink commands (Linux / cluster)

1. Clone the repo to `~/.agents`:
   ```bash
   git clone git@github.com:<your-user>/<your-repo>.git ~/.agents
   ```
2. Create the symlinks once (check that `~/.claude/skills` is empty or duplicated before removing it):
   ```bash
   mkdir -p ~/.gemini ~/.claude ~/.codex ~/.grok
   ln -sfn ~/.agents/AGENTS.md ~/.gemini/GEMINI.md
   ln -sfn ~/.agents/AGENTS.md ~/.claude/CLAUDE.md
   ln -sfn ~/.agents/AGENTS.md ~/.codex/AGENTS.md
   ln -sfn ~/.agents/AGENTS.md ~/.grok/AGENTS.md
   rm -rf ~/.claude/skills && ln -sfn ~/.agents/skills ~/.claude/skills
   ```

### Keeping machines in sync

```bash
git -C ~/.agents pull
```
