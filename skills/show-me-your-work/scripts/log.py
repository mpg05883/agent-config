#!/usr/bin/env python3
"""Append a well-formed row to a show-me-your-work decision log (TSV).

Usage:
  python log.py <logfile> <phase> <decision> <why> <evidence> <result>
  python log.py --json <logfile>  # JSON object on stdin
"""

from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
import time
from typing import Iterator

HEADER = "ts\tphase\tdecision\twhy\tevidence\tresult\n"
FORMULA_PREFIXES = ("=", "+", "-", "@", '"')
REQUIRED_FIELDS = ("phase", "decision", "why", "evidence", "result")

# All characters that Python's str.splitlines() treats as line breaks, plus tab
# and NUL.
_STRIP_TABLE = str.maketrans(
    {
        "\t": " ",
        "\n": " ",
        "\r": " ",
        "\x00": " ",
        "\x0b": " ",
        "\x0c": " ",
        "\x1c": " ",
        "\x1d": " ",
        "\x1e": " ",
        "\x85": " ",
        "\u2028": " ",
        "\u2029": " ",
    }
)


def clean(value: str) -> str:
    sanitized = value.translate(_STRIP_TABLE)
    if sanitized.lstrip().startswith(FORMULA_PREFIXES):
        return "'" + sanitized
    return sanitized


@contextmanager
def _exclusive_lock(fd: int, timeout_s: float = 2.0) -> Iterator[None]:
    if os.name == "nt":
        import msvcrt

        deadline = time.monotonic() + timeout_s
        while True:
            try:
                os.lseek(fd, 0, os.SEEK_SET)
                msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                break
            except OSError:
                if time.monotonic() >= deadline:
                    raise TimeoutError("log.py: timed out waiting for file lock")
                time.sleep(0.02)
        try:
            yield
        finally:
            try:
                os.lseek(fd, 0, os.SEEK_SET)
                msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
            except OSError:
                pass
    else:
        import fcntl

        deadline = time.monotonic() + timeout_s
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    raise TimeoutError("log.py: timed out waiting for file lock")
                time.sleep(0.02)
        try:
            yield
        finally:
            try:
                fcntl.flock(fd, fcntl.LOCK_UN)
            except OSError:
                pass


def _parse_args(argv: list[str]) -> tuple[Path, list[str]]:
    if len(argv) == 3 and argv[1] == "--json":
        logfile = Path(argv[2])
        raw = sys.stdin.read().lstrip("\ufeff")
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"log.py: invalid JSON on stdin: {exc}") from exc
        if not isinstance(obj, dict):
            raise ValueError("log.py: stdin JSON must be an object")
        missing = [k for k in REQUIRED_FIELDS if k not in obj]
        if missing:
            raise ValueError(f"log.py: missing JSON keys: {', '.join(missing)}")
        values = [str(obj[k]) for k in REQUIRED_FIELDS]
        return logfile, values

    if len(argv) == 7 and argv[1] != "--json":
        return Path(argv[1]), list(argv[2:7])

    raise ValueError(
        "usage: log.py <logfile> <phase> <decision> <why> <evidence> <result>\n"
        "   or: log.py --json <logfile>"
    )


def main(argv: list[str]) -> int:
    try:
        logfile, raw_values = _parse_args(argv)
    except ValueError as exc:
        sys.stderr.write(str(exc) + "\n")
        return 1

    if logfile.parent and str(logfile.parent) != ".":
        logfile.parent.mkdir(parents=True, exist_ok=True)

    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    fields = [ts, *(clean(val) for val in raw_values)]
    row = "\t".join(fields) + "\n"

    flags = os.O_RDWR | os.O_CREAT
    if hasattr(os, "O_BINARY"):
        flags |= os.O_BINARY
    fd = os.open(str(logfile), flags, 0o666)
    try:
        with _exclusive_lock(fd):
            size = os.fstat(fd).st_size
            prefix = ""
            if size == 0:
                prefix = HEADER
            else:
                os.lseek(fd, size - 1, os.SEEK_SET)
                if os.read(fd, 1) != b"\n":
                    prefix = "\n"
            payload = (prefix + row).encode("utf-8")
            os.lseek(fd, 0, os.SEEK_END)
            view = memoryview(payload)
            written = 0
            while written < len(payload):
                n = os.write(fd, view[written:])
                if n <= 0:
                    raise OSError("log.py: short write")
                written += n
    finally:
        os.close(fd)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
