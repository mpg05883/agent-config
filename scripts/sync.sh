#!/usr/bin/env bash
set -euo pipefail

AGENTS_DIR="${AGENTS_DIR:-${HOME}/.agents}"
BRANCH="${AGENTS_SYNC_BRANCH:-main}"
export GIT_TERMINAL_PROMPT=0

timestamp() {
  date '+%Y-%m-%d %H:%M:%S'
}

if ! git -C "${AGENTS_DIR}" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "[$(timestamp)] [error] ${AGENTS_DIR} is not a git repository" >&2
  exit 1
fi

if ! git -C "${AGENTS_DIR}" fetch -q origin "${BRANCH}"; then
  echo "[$(timestamp)] [error] git fetch origin ${BRANCH} failed" >&2
  exit 1
fi

LOCAL_SHA="$(git -C "${AGENTS_DIR}" rev-parse HEAD)"
REMOTE_SHA="$(git -C "${AGENTS_DIR}" rev-parse "origin/${BRANCH}")"

# Already up to date (or local branch is ahead of origin)
if git -C "${AGENTS_DIR}" merge-base --is-ancestor "${REMOTE_SHA}" "${LOCAL_SHA}" 2>/dev/null; then
  exit 0
fi

# Skip pull if tracked files have local modifications
if ! git -C "${AGENTS_DIR}" diff --quiet || ! git -C "${AGENTS_DIR}" diff --cached --quiet; then
  echo "[$(timestamp)] [skip] Local uncommitted changes in ${AGENTS_DIR} — skipping pull" >&2
  exit 1
fi

if ! git -C "${AGENTS_DIR}" pull --ff-only -q origin "${BRANCH}"; then
  echo "[$(timestamp)] [error] git pull --ff-only failed (local branch may have diverged)" >&2
  exit 1
fi

echo "[$(timestamp)] Updated ${LOCAL_SHA:0:7} -> ${REMOTE_SHA:0:7}"

if [[ "${AGENTS_SYNC_SKIP_LINKS:-0}" != "1" && -f "${AGENTS_DIR}/setup.sh" ]]; then
  bash "${AGENTS_DIR}/setup.sh" --links-only
fi
