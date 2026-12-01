#!/usr/bin/env bash
set -euo pipefail

AGENTS_DIR="${HOME}/.agents"
LINKS_ONLY=false

if [[ "${1:-}" == "--links-only" ]]; then
  LINKS_ONLY=true
fi

echo "==> Setting up global agent rules and skills from ${AGENTS_DIR}"

# 1. Create agent config directories and symlinks
mkdir -p "${HOME}/.gemini" "${HOME}/.claude" "${HOME}/.codex" "${HOME}/.grok"

ln -sfn "${AGENTS_DIR}/AGENTS.md" "${HOME}/.gemini/GEMINI.md"
ln -sfn "${AGENTS_DIR}/AGENTS.md" "${HOME}/.claude/CLAUDE.md"
ln -sfn "${AGENTS_DIR}/AGENTS.md" "${HOME}/.codex/AGENTS.md"
ln -sfn "${AGENTS_DIR}/AGENTS.md" "${HOME}/.grok/AGENTS.md"

# Safely replace ~/.claude/skills with a symlink (back up if it is a real directory)
if [[ -d "${HOME}/.claude/skills" && ! -L "${HOME}/.claude/skills" ]]; then
  BACKUP="${HOME}/.claude/skills.bak.$(date +%Y%m%d%H%M%S)"
  echo "==> Backing up existing ~/.claude/skills to ${BACKUP}"
  mv "${HOME}/.claude/skills" "${BACKUP}"
fi
ln -sfn "${AGENTS_DIR}/skills" "${HOME}/.claude/skills"

echo "==> Symlinks created:"
ls -l "${HOME}/.gemini/GEMINI.md" \
      "${HOME}/.claude/CLAUDE.md" \
      "${HOME}/.codex/AGENTS.md" \
      "${HOME}/.grok/AGENTS.md" \
      "${HOME}/.claude/skills"

if [[ "${LINKS_ONLY}" == true ]]; then
  echo "==> Done (--links-only)."
  exit 0
fi

# 2. Install agent CLIs if missing
echo ""
echo "==> Checking agent CLIs..."

if ! command -v claude >/dev/null 2>&1; then
  echo "==> Installing Claude Code CLI..."
  curl -fsSL https://claude.ai/install.sh | bash
else
  echo "  [ok] claude already installed ($(command -v claude))"
fi

if ! command -v codex >/dev/null 2>&1; then
  echo "==> Installing OpenAI Codex CLI..."
  curl -fsSL https://chatgpt.com/codex/install.sh | sh
else
  echo "  [ok] codex already installed ($(command -v codex))"
fi

if ! command -v grok >/dev/null 2>&1; then
  echo "==> Installing Grok Build CLI..."
  curl -fsSL https://x.ai/cli/install.sh | bash
else
  echo "  [ok] grok already installed ($(command -v grok))"
fi

if ! command -v gemini >/dev/null 2>&1; then
  if command -v npm >/dev/null 2>&1; then
    echo "==> Installing Gemini CLI..."
    NPM_PREFIX="$(npm config get prefix)"
    if [[ ! -w "${NPM_PREFIX}/lib" ]]; then
      echo "  (global npm prefix is not writable — installing to ~/.npm-global)"
      mkdir -p "${HOME}/.npm-global"
      npm config set prefix "${HOME}/.npm-global"
      export PATH="${HOME}/.npm-global/bin:${PATH}"
    fi
    npm install -g @google/gemini-cli
  else
    echo "  [skip] npm not found — install Node.js, then run: npm install -g @google/gemini-cli"
  fi
else
  echo "  [ok] gemini already installed ($(command -v gemini))"
fi

echo ""
echo "==> Setup complete. Restart your shell (or run 'source ~/.bashrc') to use any newly installed CLIs."
