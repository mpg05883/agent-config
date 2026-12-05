#!/usr/bin/env bash
set -euo pipefail

AGENTS_DIR="${HOME}/.agents"
LINKS_ONLY=false

if [[ "${1:-}" == "--links-only" ]]; then
  LINKS_ONLY=true
fi

echo "==> Setting up global agent rules and skills from ${AGENTS_DIR}"

# 1. Create agent config directories and symlinks
mkdir -p "${HOME}/.gemini/config/skills" \
         "${HOME}/.gemini/skills" \
         "${HOME}/.claude" \
         "${HOME}/.codex/skills" \
         "${HOME}/.grok/skills"

ln -sfn "${AGENTS_DIR}/AGENTS.md" "${HOME}/.gemini/GEMINI.md"
ln -sfn "${AGENTS_DIR}/AGENTS.md" "${HOME}/.claude/CLAUDE.md"
ln -sfn "${AGENTS_DIR}/AGENTS.md" "${HOME}/.codex/AGENTS.md"
ln -sfn "${AGENTS_DIR}/AGENTS.md" "${HOME}/.grok/AGENTS.md"

# Link each shared skill individually into ~/.claude/skills/ so Claude-only dirs (like synced/) stay isolated
if [[ -L "${HOME}/.claude/skills" ]]; then
  rm "${HOME}/.claude/skills"
fi
mkdir -p "${HOME}/.claude/skills"
if [[ -d "${AGENTS_DIR}/skills" ]]; then
  for skill_dir in "${AGENTS_DIR}/skills"/*; do
    [[ -d "${skill_dir}" ]] || continue
    skill_name="$(basename "${skill_dir}")"
    case "${skill_name}" in
      .trash|synced) continue ;;
    esac
    ln -sfn "${skill_dir}" "${HOME}/.claude/skills/${skill_name}"
  done
fi

# Link non-Claude skills (e.g. declaude) ONLY into non-Claude agents
if [[ -d "${AGENTS_DIR}/non-claude-skills" ]]; then
  for skill_dir in "${AGENTS_DIR}/non-claude-skills"/*; do
    [[ -d "${skill_dir}" ]] || continue
    skill_name="$(basename "${skill_dir}")"
    ln -sfn "${skill_dir}" "${HOME}/.gemini/config/skills/${skill_name}"
    ln -sfn "${skill_dir}" "${HOME}/.gemini/skills/${skill_name}"
    ln -sfn "${skill_dir}" "${HOME}/.codex/skills/${skill_name}"
    ln -sfn "${skill_dir}" "${HOME}/.grok/skills/${skill_name}"
  done
fi

# Link Gemini/Antigravity-only skills (e.g. gh-pr) ONLY into ~/.gemini/config/skills
if [[ -d "${AGENTS_DIR}/gemini-skills" ]]; then
  for skill_dir in "${AGENTS_DIR}/gemini-skills"/*; do
    [[ -d "${skill_dir}" ]] || continue
    skill_name="$(basename "${skill_dir}")"
    ln -sfn "${skill_dir}" "${HOME}/.gemini/config/skills/${skill_name}"
  done
fi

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

if ! command -v agy >/dev/null 2>&1; then
  echo "==> Installing Antigravity CLI (agy)..."
  curl -fsSL https://antigravity.google/cli/install.sh | bash
else
  echo "  [ok] agy already installed ($(command -v agy))"
fi

# Configure default permissions and sandboxed auto mode in Antigravity CLI settings.json
AGY_SETTINGS="${HOME}/.gemini/antigravity-cli/settings.json"
mkdir -p "$(dirname "${AGY_SETTINGS}")"
echo "==> Updating ${AGY_SETTINGS} with default permissions and auto mode..."
if command -v python3 >/dev/null 2>&1; then
  python3 - "${AGY_SETTINGS}" <<'PY'
import json, os, sys

path = sys.argv[1]
allow_rules = [
    "command(git)",
    "command(gh)",
    "command(python)",
    "command(python3)",
    "command(pytest)",
    "command(uv)",
    "command(pip)",
    "command(npm)",
    "command(npx)",
    "command(node)",
]
deny_rules = [
    "command(git push --force)",
    "command(git push -f)",
    "command(git push --force-with-lease)",
    "command(git reset --hard)",
    "command(git clean -fd)",
    "command(rm -rf)",
]

data = {}
if os.path.exists(path) and os.path.getsize(path) > 0:
    try:
        with open(path, "r", encoding="utf-8") as f:
            loaded = json.load(f)
        if isinstance(loaded, dict):
            data = loaded
        else:
            print(f"  [warn] {path} is not a JSON object — skipping permissions update", file=sys.stderr)
            sys.exit(0)
    except json.JSONDecodeError as e:
        print(f"  [warn] {path} has invalid JSON ({e}) — skipping permissions update", file=sys.stderr)
        sys.exit(0)

data.setdefault("agentMode", "auto")
data.setdefault("enableTerminalSandbox", True)

perms = data.setdefault("permissions", {})
if not isinstance(perms, dict):
    print(f"  [warn] permissions in {path} is not a JSON object — skipping", file=sys.stderr)
    sys.exit(0)

for key, rules in (("allow", allow_rules), ("deny", deny_rules)):
    existing = perms.get(key)
    if existing is None:
        existing = []
    elif not isinstance(existing, list):
        print(f"  [warn] permissions.{key} in {path} is not a list — skipping", file=sys.stderr)
        continue
    for rule in rules:
        if rule not in existing:
            existing.append(rule)
    perms[key] = existing

tmp_path = f"{path}.tmp"
with open(tmp_path, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)
    f.write("\n")
os.replace(tmp_path, path)
PY
elif [[ ! -s "${AGY_SETTINGS}" ]]; then
  cat > "${AGY_SETTINGS}" <<'JSON'
{
  "agentMode": "auto",
  "enableTerminalSandbox": true,
  "permissions": {
    "allow": [
      "command(git)",
      "command(gh)",
      "command(python)",
      "command(python3)",
      "command(pytest)",
      "command(uv)",
      "command(pip)",
      "command(npm)",
      "command(npx)",
      "command(node)"
    ],
    "deny": [
      "command(git push --force)",
      "command(git push -f)",
      "command(git push --force-with-lease)",
      "command(git reset --hard)",
      "command(git clean -fd)",
      "command(rm -rf)"
    ]
  }
}
JSON
else
  echo "  [warn] python3 not found and ${AGY_SETTINGS} already exists — merge permissions manually"
fi

if ! command -v claude >/dev/null 2>&1; then
  echo "==> Installing Claude Code CLI..."
  curl -fsSL https://claude.ai/install.sh | bash
else
  echo "  [ok] claude already installed ($(command -v claude))"
fi

if ! command -v codex >/dev/null 2>&1; then
  echo "==> Installing OpenAI Codex CLI..."
  curl -fsSL https://chatgpt.com/codex/install.sh | CODEX_NON_INTERACTIVE=1 sh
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

if ! command -v gh >/dev/null 2>&1; then
  case "$(uname -m)" in
    x86_64|amd64) GH_ARCH="amd64" ;;
    aarch64|arm64) GH_ARCH="arm64" ;;
    *) GH_ARCH="" ;;
  esac

  if [[ -z "${GH_ARCH}" ]]; then
    echo "  [skip] Unsupported architecture ($(uname -m)) for automatic gh install"
  else
    echo "==> Installing GitHub CLI (gh) into ~/.local/bin..."
    GH_TAG="$(curl -fsSLI -o /dev/null -w '%{url_effective}' https://github.com/cli/cli/releases/latest | sed 's#.*/tag/##')"
    GH_VER="${GH_TAG#v}"
    if [[ -n "${GH_VER}" && "${GH_VER}" != *"/"* ]]; then
      GH_TMP="$(mktemp -d)"
      if curl -fsSL "https://github.com/cli/cli/releases/download/v${GH_VER}/gh_${GH_VER}_linux_${GH_ARCH}.tar.gz" \
        | tar -xz -C "${GH_TMP}"; then
        mkdir -p "${HOME}/.local/bin"
        install -m 755 "${GH_TMP}/gh_${GH_VER}_linux_${GH_ARCH}/bin/gh" "${HOME}/.local/bin/gh"
        echo "  [ok] gh v${GH_VER} installed to ${HOME}/.local/bin/gh (run 'gh auth login' to authenticate)"
      else
        echo "  [warn] Failed to download or extract gh v${GH_VER}"
      fi
      rm -rf "${GH_TMP}"
    else
      echo "  [warn] Could not resolve latest gh release version — skipping gh install"
    fi
  fi
else
  echo "  [ok] gh already installed ($(command -v gh))"
fi

echo ""
echo "==> Setup complete. Restart your shell (or run 'source ~/.bashrc') to use any newly installed CLIs."
