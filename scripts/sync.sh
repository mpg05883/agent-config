#!/usr/bin/env bash
# Legacy path: cron entries added before sync.sh moved to cli/ still run this
# file. Forwards to cli/sync.sh. Once every machine has re-run
# `bash ~/.agents/cli/setup.sh --links-only --install-cron`, delete this file.
exec bash "$(dirname "${BASH_SOURCE[0]}")/../cli/sync.sh" "$@"
