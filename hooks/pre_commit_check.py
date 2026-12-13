#!/usr/bin/env python3
"""Does nothing. Commit checks now live in each repo's git hook.

A missing hook script exits with code 2, which blocks every shell command.
Delete this once every machine has run ``cli/setup.sh --hooks-only``.
"""
