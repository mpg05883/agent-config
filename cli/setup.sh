#!/usr/bin/env bash
# Set up global agent config from ~/.agents on this machine.
#
# Usage: bash cli/setup.sh [--links-only | --hooks-only] [--install-cron]
#   --links-only    Only link AGENTS.md and skills, skip CLI installs.
#   --hooks-only    Only register the agent hooks and this repo's git hook.
#                   Leaves your own AGENTS.md and CLAUDE.md alone.
#   --install-cron  Also run the auto-sync every hour (crontab, or Task
#                   Scheduler on Windows).
#
# Links AGENTS.md into the Gemini, Claude, Codex and Grok config folders, and
# links skills per agent (skills/ -> Claude, skills-extra/non-claude -> the
# non-Claude agents, skills-extra/gemini -> Antigravity only). Then installs
# any missing agent CLIs and registers the hooks. Safe to re-run.
set -euo pipefail

AGENTS_DIR="${AGENTS_DIR:-${HOME}/.agents}"
LINKS_ONLY=false
HOOKS_ONLY=false
INSTALL_CRON=false

for arg in "$@"; do
  case "${arg}" in
    --links-only) LINKS_ONLY=true ;;
    --hooks-only) HOOKS_ONLY=true ;;
    --install-cron) INSTALL_CRON=true ;;
    *)
      echo "Usage: bash cli/setup.sh [--links-only | --hooks-only] [--install-cron]" >&2
      exit 1
      ;;
  esac
done

install_sync_cron() {
  local sync_script="${AGENTS_DIR}/cli/sync.sh"
  local log_file="${AGENTS_DIR}/.sync.log"
  local cron_line="0 * * * * bash \"${sync_script}\" >> \"${log_file}\" 2>&1"
  local existing
  existing="$(crontab -l 2>/dev/null || true)"
  {
    if [[ -n "${existing}" ]]; then
      printf '%s\n' "${existing}" | grep -Ev '(scripts|cli)/sync\.sh|git -C ~/\.agents pull' || true
    fi
    printf '%s\n' "${cron_line}"
  } | crontab -
  echo "==> Installed hourly auto-sync cron job:"
  echo "  ${cron_line}"
}

install_sync_task() {
  local bash_exe
  bash_exe="$(cygpath -w "$(command -v bash)")"
  local sync="bash '${AGENTS_DIR}/cli/sync.sh' >> '${AGENTS_DIR}/.sync.log' 2>&1"
  MSYS_NO_PATHCONV=1 schtasks /Create /F /SC HOURLY /TN agent-config-sync \
    /TR "\"${bash_exe}\" -lc \"${sync}\""
  echo "==> Installed hourly auto-sync task (agent-config-sync)"
}

install_schedule() {
  case "$(uname -s)" in
    MINGW* | MSYS*) install_sync_task ;;
    *) install_sync_cron ;;
  esac
}

# Windows may have a python3 that only opens the Store, so run each one.
PYTHON=""
for candidate in python3 python; do
  if "${candidate}" -c "" >/dev/null 2>&1; then
    PYTHON="${candidate}"
    break
  fi
done
if [[ -z "${PYTHON}" ]]; then
  echo "  [error] Python is required" >&2
  exit 1
fi

register_hooks() {
  echo "==> Registering agent hooks..."
  "${PYTHON}" "${AGENTS_DIR}/scripts/register_hooks.py" --home "${HOME}" --agents-dir "${AGENTS_DIR}"
  if git -C "${AGENTS_DIR}" rev-parse --git-dir >/dev/null 2>&1; then
    git -C "${AGENTS_DIR}" config core.hooksPath .githooks
  fi
}

if [[ "${HOOKS_ONLY}" == true ]]; then
  register_hooks
  if [[ "${INSTALL_CRON}" == true ]]; then
    install_schedule
  fi
  echo "==> Done (--hooks-only)."
  exit 0
fi

echo "==> Setting up global agent rules and skills from ${AGENTS_DIR}"

# 1. Create agent config directories and symlinks
mkdir -p "${HOME}/.gemini/config/skills" \
         "${HOME}/.gemini/skills" \
         "${HOME}/.claude" \
         "${HOME}/.codex/skills" \
         "${HOME}/.grok/skills"

# Git Bash's plain `ln -s` copies instead of linking, so ask for a real symlink there.
for rules in .gemini/GEMINI.md .claude/CLAUDE.md .codex/AGENTS.md .grok/AGENTS.md; do
  [[ "${HOME}/${rules}" -ef "${AGENTS_DIR}/AGENTS.md" ]] && continue
  if ! MSYS=winsymlinks:nativestrict ln -sfn "${AGENTS_DIR}/AGENTS.md" "${HOME}/${rules}"; then
    echo "  [warn] Could not link ~/${rules} (on Windows, enable Developer Mode)"
  fi
done

# Skill folders are linked by link_skills.py: symlinks everywhere (a junction on Windows
# without Developer Mode). It upgrades a junction to the same skill to a symlink and
# leaves anything else already at the destination (except a dangling link) alone.
link_skills() {
  if [[ -d "${AGENTS_DIR}/$1" ]]; then
    "${PYTHON}" "${AGENTS_DIR}/scripts/link_skills.py" "${AGENTS_DIR}/$1" "${HOME}/$2"
  fi
}

# Link each shared skill individually into ~/.claude/skills/ so Claude-only dirs (like synced/) stay isolated
if [[ -L "${HOME}/.claude/skills" ]]; then
  rm "${HOME}/.claude/skills"
fi
mkdir -p "${HOME}/.claude/skills"
link_skills skills .claude/skills

# Link non-Claude skills (e.g. declaude) ONLY into non-Claude agents
for dest in .gemini/config/skills .gemini/skills .codex/skills .grok/skills; do
  link_skills skills-extra/non-claude "${dest}"
done

# Link Gemini/Antigravity-only skills (e.g. gh-pr) ONLY into ~/.gemini/config/skills
link_skills skills-extra/gemini .gemini/config/skills

echo "==> Symlinks created:"
ls -l "${HOME}/.gemini/GEMINI.md" \
      "${HOME}/.claude/CLAUDE.md" \
      "${HOME}/.codex/AGENTS.md" \
      "${HOME}/.grok/AGENTS.md" \
      "${HOME}/.claude/skills" || true  # a failed rules link was already reported

if [[ "${LINKS_ONLY}" == true ]]; then
  if [[ "${INSTALL_CRON}" == true ]]; then
    install_schedule
  fi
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

register_hooks

echo "==> Adding Claude Code deny rules..."
"${PYTHON}" "${AGENTS_DIR}/scripts/merge_claude_rules.py" --home "${HOME}"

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

if [[ "${INSTALL_CRON}" == true ]]; then
  echo ""
  install_schedule
fi

echo ""
echo "==> Setup complete. Restart your shell (or run 'source ~/.bashrc') to use any newly installed CLIs."
