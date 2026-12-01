#!/usr/bin/env bash
set -euo pipefail

AGENTS_DIR="${HOME}/.agents"

mkdir -p "${HOME}/.gemini" "${HOME}/.claude" "${HOME}/.codex" "${HOME}/.grok"

ln -sfn "${AGENTS_DIR}/AGENTS.md" "${HOME}/.gemini/GEMINI.md"
ln -sfn "${AGENTS_DIR}/AGENTS.md" "${HOME}/.claude/CLAUDE.md"
ln -sfn "${AGENTS_DIR}/AGENTS.md" "${HOME}/.codex/AGENTS.md"
ln -sfn "${AGENTS_DIR}/AGENTS.md" "${HOME}/.grok/AGENTS.md"

CLAUDE_SKILLS="${HOME}/.claude/skills"
if [ -d "${CLAUDE_SKILLS}" ] && [ ! -L "${CLAUDE_SKILLS}" ]; then
  BACKUP="${CLAUDE_SKILLS}.bak.$(date +%Y%m%d%H%M%S)"
  echo "Backing up existing ${CLAUDE_SKILLS} to ${BACKUP}"
  mv "${CLAUDE_SKILLS}" "${BACKUP}"
fi
ln -sfn "${AGENTS_DIR}/skills" "${CLAUDE_SKILLS}"

echo "Done: linked global AGENTS.md and ~/.claude/skills to ${AGENTS_DIR}"
