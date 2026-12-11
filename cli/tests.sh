#!/usr/bin/env bash
# Run the pytest tests in tests/.
#
# Usage: bash cli/tests.sh [TEST ...]
#   TEST  A file in tests/, with or without the .py extension: test_sync,
#         test_sync.py or tests/test_sync.py. Several can be given.
#         With no TEST, runs every file in tests/.
#
# Uses `uv run pytest` when uv is installed, else `python -m pytest`.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT}"

targets=()
if [[ $# -eq 0 ]]; then
  targets=(tests)
else
  for name in "$@"; do
    name="${name#tests/}"
    name="${name%.py}"
    if [[ -z "${name}" || "${name}" == */* ]]; then
      echo "[error] give a file name from tests/, not a path: ${name}" >&2
      exit 1
    fi
    file="tests/${name}.py"
    if [[ ! -f "${file}" ]]; then
      echo "[error] no such test file: ${file}" >&2
      echo "Available: $(cd tests && ls test_*.py | sed 's/\.py$//' | tr '\n' ' ')" >&2
      exit 1
    fi
    targets+=("${file}")
  done
fi

if command -v uv >/dev/null 2>&1; then
  exec uv run pytest -q "${targets[@]}"
elif command -v python3 >/dev/null 2>&1; then
  exec python3 -m pytest -q "${targets[@]}"
else
  exec python -m pytest -q "${targets[@]}"
fi
