#!/usr/bin/env python3
"""Append a well-formed row to a show-me-your-work decision log (TSV).

Usage:
  python log.py <logfile> <phase> <decision> <why> <evidence> <result>
"""

from datetime import datetime, timezone
import os
from pathlib import Path
import sys

HEADER = "ts\tphase\tdecision\twhy\tevidence\tresult\n"
FORMULA_PREFIXES = ("=", "+", "-", "@", '"')


def clean(value: str) -> str:
    sanitized = value.replace("\t", " ").replace("\n", " ").replace("\r", " ")
    if sanitized.startswith(FORMULA_PREFIXES):
        return "'" + sanitized
    return sanitized


def main(argv: list[str]) -> int:
    if len(argv) != 7:
        sys.stderr.write(
            "usage: log.py <logfile> <phase> <decision> <why> <evidence> <result>\n"
        )
        return 1

    logfile = Path(argv[1])
    if logfile.parent and str(logfile.parent) != ".":
        logfile.parent.mkdir(parents=True, exist_ok=True)

    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    fields = [ts, *(clean(arg) for arg in argv[2:7])]
    row = "\t".join(fields) + "\n"

    with logfile.open("a", encoding="utf-8", newline="") as handle:
        prefix = HEADER if os.fstat(handle.fileno()).st_size == 0 else ""
        handle.write(prefix + row)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
