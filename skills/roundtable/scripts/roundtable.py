#!/usr/bin/env python3
"""Cross-platform 2-round multi-agent roundtable orchestrator.

Supports any combination of installed coding-agent CLIs:
  - agy    (Antigravity / Gemini)
  - claude (Claude Code)
  - codex  (OpenAI Codex)
  - grok   (Grok Build)

Usage:
  # Round 1: independent audits/proposals in parallel
  python roundtable.py round1 --work-dir ./rt --exclude agy \
      --topic "Design a caching layer for X" --context src/cache.py

  # Round 2: cross-model critique (reads every round1_*.md in --work-dir)
  python roundtable.py round2 --work-dir ./rt --exclude agy
"""

from __future__ import annotations

import argparse
import concurrent.futures
import shutil
import subprocess
import sys
import time
from pathlib import Path

ALL_MODELS = ("agy", "claude", "codex", "grok")

MODEL_ALIASES = {
    "agy": "agy",
    "antigravity": "agy",
    "gemini": "agy",
    "claude": "claude",
    "claude-code": "claude",
    "anthropic": "claude",
    "codex": "codex",
    "openai": "codex",
    "grok": "grok",
    "grok-build": "grok",
    "xai": "grok",
}

SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    "node_modules",
    "__pycache__",
    ".venv",
    "venv",
    ".mypy_cache",
    ".pytest_cache",
    "dist",
    "build",
}


def normalize_model(name: str) -> str:
    key = name.strip().lower()
    if key not in MODEL_ALIASES:
        valid = ", ".join(ALL_MODELS)
        raise argparse.ArgumentTypeError(
            f"Unknown model/agent '{name}'. Expected one of: {valid}"
        )
    return MODEL_ALIASES[key]


def collect_context(paths: list[str], max_bytes: int) -> str:
    if not paths:
        return ""
    blocks: list[str] = []
    used = 0
    truncated = False

    def add_file(file_path: Path, display_name: str) -> None:
        nonlocal used, truncated
        if truncated:
            return
        try:
            raw = file_path.read_bytes()
        except OSError as exc:
            blocks.append(f"=== FILE: {display_name} (unreadable: {exc}) ===")
            return
        if b"\x00" in raw[:4096]:
            blocks.append(f"=== FILE: {display_name} (binary, {len(raw)} bytes — omitted) ===")
            return
        text = raw.decode("utf-8", errors="replace")
        if used + len(text.encode("utf-8")) > max_bytes:
            remaining = max(0, max_bytes - used)
            snippet = text[:remaining]
            blocks.append(
                f"=== FILE: {display_name} (truncated at context cap) ===\n"
                f"{snippet}\n=== END FILE: {display_name} ==="
            )
            used = max_bytes
            truncated = True
            return
        blocks.append(
            f"=== FILE: {display_name} ===\n{text}\n=== END FILE: {display_name} ==="
        )
        used += len(text.encode("utf-8"))

    for raw_p in paths:
        p = Path(raw_p).expanduser()
        if not p.exists():
            blocks.append(f"=== MISSING CONTEXT PATH: {raw_p} ===")
            continue
        if p.is_file():
            add_file(p, str(p))
        elif p.is_dir():
            for child in sorted(p.rglob("*")):
                if any(part in SKIP_DIRS for part in child.parts):
                    continue
                if child.is_file():
                    rel = child.relative_to(p)
                    add_file(child, f"{p.name}/{rel.as_posix()}")

    return "\n\n".join(blocks)


def build_round1_prompt(topic: str, context_bundle: str, panel: list[str]) -> str:
    panel_str = ", ".join(panel)
    context_section = (
        f"\n\n## Provided Context\n\n{context_bundle}\n" if context_bundle else ""
    )
    return f"""You are participating in **Round 1** of a multi-model roundtable ({panel_str}).

## Topic / Task
{topic}

## Rules
- Do NOT edit any files or run mutating commands. Output ONLY your structured Markdown response.
- Be concrete, specific, and opinionated — avoid generic filler.
- Cite exact files, lines, symbols, or constraints where relevant.

## Required Structure
1. **Diagnosis / Core Take** — your high-level framing of the problem or opportunity.
2. **Concrete Proposals** — specific, actionable recommendations (ordered by impact).
3. **Risks & Tradeoffs** — what could break, what must NOT be watered down, and edge cases.
4. **Open Questions** — any ambiguity or decision that needs alignment in Round 2.
{context_section}"""


def build_round2_prompt(work_dir: Path) -> str:
    round1_files = sorted(work_dir.glob("round1_*.md"))
    if not round1_files:
        raise FileNotFoundError(
            f"No round1_*.md files found in {work_dir}. Run round1 first."
        )

    reviews: list[str] = []
    participants: list[str] = []
    for path in round1_files:
        model_name = path.stem.removeprefix("round1_")
        participants.append(model_name)
        content = path.read_text(encoding="utf-8", errors="replace").strip()
        reviews.append(
            f"=== ROUND 1 BY {model_name.upper()} ===\n{content}\n=== END {model_name.upper()} ==="
        )

    joined = "\n\n".join(reviews)
    panel_str = ", ".join(participants)
    return f"""You are in **Round 2 (Cross-Model Critique)** of a multi-model roundtable ({panel_str}).

Below are the independent Round 1 responses from all participating models. Read them carefully and respond directly to the other models by name.

## Rules
- Do NOT edit any files or run mutating commands. Output ONLY your structured Markdown response.
- Be direct, specific, and concise. Retract your own Round 1 points if another model made a stronger case.

## Required Structure
1. **Strong Agreements** — points where the group converges and should definitely ship.
2. **Pushback & Disagreements** — call out specific suggestions from other models (by name) that over-engineer, miss constraints, or weaken utility, and explain why.
3. **Best Catches You Missed** — anything another model caught in Round 1 that you missed.
4. **Final Concrete Action Checklist** — the exact minimal set of changes or decisions you endorse for consensus.

{joined}
"""


def run_agy(
    prompt_text: str, out_path: Path, work_dir: Path, timeout: int
) -> tuple[str, int, float, str]:
    t0 = time.time()
    cmd = [
        "agy",
        "-p",
        "--mode",
        "plan",
        "--output-format",
        "text",
        "--disable-slash-commands",
    ]
    proc = subprocess.run(
        cmd,
        input=prompt_text,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        cwd=str(work_dir),
    )
    elapsed = time.time() - t0
    if proc.returncode == 0 and proc.stdout.strip():
        out_path.write_text(proc.stdout.strip() + "\n", encoding="utf-8")
        return ("agy", 0, elapsed, f"ok ({len(proc.stdout)} chars)")
    err = (proc.stderr or proc.stdout or "")[:500]
    return ("agy", proc.returncode or 1, elapsed, f"FAILED: {err}")


def run_claude(
    prompt_text: str, out_path: Path, work_dir: Path, timeout: int
) -> tuple[str, int, float, str]:
    t0 = time.time()
    cmd = ["claude", "-p", "--permission-mode", "plan"]
    proc = subprocess.run(
        cmd,
        input=prompt_text,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        cwd=str(work_dir),
    )
    elapsed = time.time() - t0
    if proc.returncode == 0 and proc.stdout.strip():
        out_path.write_text(proc.stdout.strip() + "\n", encoding="utf-8")
        return ("claude", 0, elapsed, f"ok ({len(proc.stdout)} chars)")
    err = (proc.stderr or proc.stdout or "")[:500]
    return ("claude", proc.returncode or 1, elapsed, f"FAILED: {err}")


def run_codex(
    prompt_text: str, out_path: Path, work_dir: Path, timeout: int
) -> tuple[str, int, float, str]:
    t0 = time.time()
    cmd = [
        "codex",
        "exec",
        "-s",
        "read-only",
        "--skip-git-repo-check",
        "-C",
        str(work_dir),
        "-o",
        str(out_path),
        "-",
    ]
    proc = subprocess.run(
        cmd,
        input=prompt_text,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        cwd=str(work_dir),
    )
    elapsed = time.time() - t0
    if proc.returncode == 0 and out_path.exists() and out_path.stat().st_size > 0:
        size = out_path.stat().st_size
        return ("codex", 0, elapsed, f"ok ({size} bytes)")
    err = (proc.stderr or proc.stdout or "")[:500]
    return ("codex", proc.returncode or 1, elapsed, f"FAILED: {err}")


def run_grok(
    prompt_file: Path, out_path: Path, work_dir: Path, timeout: int
) -> tuple[str, int, float, str]:
    t0 = time.time()
    cmd = [
        "grok",
        "--permission-mode",
        "plan",
        "--no-subagents",
        "--output-format",
        "plain",
        "--prompt-file",
        str(prompt_file),
    ]
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        cwd=str(work_dir),
    )
    elapsed = time.time() - t0
    if proc.returncode == 0 and proc.stdout.strip():
        out_path.write_text(proc.stdout.strip() + "\n", encoding="utf-8")
        return ("grok", 0, elapsed, f"ok ({len(proc.stdout)} chars)")
    err = (proc.stderr or proc.stdout or "")[:500]
    return ("grok", proc.returncode or 1, elapsed, f"FAILED: {err}")


def resolve_workers(
    requested: list[str] | None, excluded: list[str] | None
) -> tuple[list[str], list[str]]:
    base = list(requested) if requested else list(ALL_MODELS)
    excl = set(excluded or [])
    candidates = [m for m in base if m not in excl]
    available: list[str] = []
    missing: list[str] = []
    for m in candidates:
        if shutil.which(m):
            available.append(m)
        else:
            missing.append(m)
    return available, missing


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Orchestrate a 2-round multi-model roundtable across local agent CLIs."
    )
    parser.add_argument("round", choices=["round1", "round2"])
    parser.add_argument(
        "--work-dir",
        required=True,
        help="Directory for prompts and round1_*.md / round2_*.md outputs.",
    )
    parser.add_argument(
        "--topic",
        help="Round 1 topic or task prompt (mutually exclusive with --topic-file).",
    )
    parser.add_argument(
        "--topic-file",
        help="Path to a text/markdown file containing the Round 1 topic.",
    )
    parser.add_argument(
        "--context",
        action="append",
        default=[],
        help="File or directory to bundle into the Round 1 prompt (repeatable).",
    )
    parser.add_argument(
        "--max-context-kb",
        type=int,
        default=200,
        help="Maximum bundled context size in KB (default: 200).",
    )
    parser.add_argument(
        "--models",
        nargs="+",
        type=normalize_model,
        help="Explicit subset of worker CLIs to run (default: agy claude codex grok).",
    )
    parser.add_argument(
        "--exclude",
        action="append",
        type=normalize_model,
        default=[],
        help="Worker CLI to exclude, typically the lead agent itself (repeatable).",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=360,
        help="Per-model timeout in seconds (default: 360).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Write the prompt file and print selected workers without executing.",
    )
    args = parser.parse_args()

    work_dir = Path(args.work_dir).expanduser().resolve()
    work_dir.mkdir(parents=True, exist_ok=True)

    workers, missing = resolve_workers(args.models, args.exclude)
    if missing:
        print(f"[warn] Skipping uninstalled CLIs: {', '.join(missing)}", file=sys.stderr)
    if not workers:
        print("[error] No runnable worker CLIs found after exclusions.", file=sys.stderr)
        return 1

    if args.round == "round1":
        stale = list(work_dir.glob("round1_*.md")) + list(work_dir.glob("round2_*.md"))
        if stale and not args.dry_run:
            print(
                f"[warn] Existing round outputs in {work_dir} ({len(stale)} files) — use a fresh --work-dir per run to avoid contamination.",
                file=sys.stderr,
            )
        if bool(args.topic) == bool(args.topic_file):
            parser.error("round1 requires exactly one of --topic or --topic-file.")
        topic_text = (
            Path(args.topic_file).expanduser().read_text(encoding="utf-8")
            if args.topic_file
            else args.topic
        )
        context_bundle = collect_context(args.context, args.max_context_kb * 1024)
        panel = sorted(set(workers) | set(args.exclude))
        prompt_text = build_round1_prompt(topic_text, context_bundle, panel)
        prompt_file = work_dir / "prompt_round1.md"
    else:
        prompt_text = build_round2_prompt(work_dir)
        prompt_file = work_dir / "prompt_round2.md"

    prompt_file.write_text(prompt_text, encoding="utf-8")
    print(f"Wrote {prompt_file} ({len(prompt_text)} chars)")
    print(f"Workers: {', '.join(workers)}")

    if args.dry_run:
        return 0

    futures = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(workers)) as ex:
        for m in workers:
            out_path = work_dir / f"{args.round}_{m}.md"
            if out_path.exists():
                out_path.unlink()
            if m == "agy":
                futures[ex.submit(run_agy, prompt_text, out_path, work_dir, args.timeout)] = m
            elif m == "claude":
                futures[ex.submit(run_claude, prompt_text, out_path, work_dir, args.timeout)] = m
            elif m == "codex":
                futures[ex.submit(run_codex, prompt_text, out_path, work_dir, args.timeout)] = m
            elif m == "grok":
                futures[ex.submit(run_grok, prompt_file, out_path, work_dir, args.timeout)] = m

        exit_code = 0
        for fut in concurrent.futures.as_completed(futures):
            model_name = futures[fut]
            try:
                name, code, elapsed, msg = fut.result()
                print(f"[{name}] exit={code} time={elapsed:.1f}s -> {msg}")
                if code != 0:
                    exit_code = 1
            except Exception as exc:
                print(f"[{model_name}] EXCEPTION: {exc}")
                exit_code = 1

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
