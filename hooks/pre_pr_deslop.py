#!/usr/bin/env python3
"""Old name of pre_shell.py, for hook configs that still point here.

A missing hook script exits with code 2, which blocks every shell command.
Delete this once every machine has run ``cli/setup.sh --hooks-only``.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pre_shell  # noqa: E402

raise SystemExit(pre_shell.main(sys.argv[1:]))
