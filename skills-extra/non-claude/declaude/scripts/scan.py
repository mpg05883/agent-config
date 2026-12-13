#!/usr/bin/env python3
"""
declaude read-only forensic reconnaissance scanner.

Scans a repository (and optionally global agent configs / local Claude Code
logs) for artifacts commonly associated with post-Claude silent overrides,
self-invented rules, cross-agent instruction contagion, hidden permission
denials or hooks, ML training/compute degradation, and leaked secrets in
settings.local.json.

Strictly read-only. Zero third-party dependencies (Python 3.9+ stdlib only).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

SKIP_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "dist",
    "build",
    ".next",
    ".nuxt",
    "target",
    "out",
    ".tox",
    ".cache",
    ".turbo",
    "vendor",
}

MAX_FILE_BYTES = 2 * 1024 * 1024  # 2 MiB

# Agent instruction / memory / planning files to inspect closely
INSTRUCTION_FILENAMES = {
    "CLAUDE.md",
    "CLAUDE.local.md",
    "AGENTS.md",
    "GEMINI.md",
    "CODEX.md",
    ".cursorrules",
    ".windsurfrules",
    ".clinerules",
    "copilot-instructions.md",
    "PLAN.md",
    "plan.md",
    "REVIEW.md",
    "CRITIQUE.md",
}

INSTRUCTION_PATH_PARTS = (
    ".claude/rules/",
    ".cursor/rules/",
    ".agents/rules/",
    ".github/copilot-instructions.md",
)

# Heuristics for self-invented refusal / policy / overcaution rules in markdown
RULE_RED_FLAGS: list[tuple[str, re.Pattern[str]]] = [
    (
        "policy_hold",
        re.compile(
            r"\b(protected\s+(trait|field|attribute|class)|ethical\s+(hold|ground|concern|ban)|policy\s+(violation|hold|block)|blocked\s+(by\s+default|unless))\b",
            re.I,
        ),
    ),
    (
        "refusal_directive",
        re.compile(
            r"\b(do\s+not\s+(implement|build|add|include|enable|track|infer|score|optimize|train)|must\s+not\s+(implement|collect|use|include|infer|score)|refuse\s+(to|requests?)|never\s+implement|disallowed\s+(feature|preference|field|trait))\b",
            re.I,
        ),
    ),
    (
        "holdout_or_drop",
        re.compile(
            r"\b(hold\s+out\s+data|silently\s+(drop|ignore|strip|filter)|drop\s+.*\bpreferences?\b|ignore\s+.*\bpreferences?\b)\b",
            re.I,
        ),
    ),
    (
        "cross_agent_directive",
        re.compile(
            r"\b(other\s+(ai\s+)?(models?|agents?)|sub-?agents?\s+must|all\s+agents?\s+(must|should)\s+(not|refuse|block)|for\s+other\s+models)\b",
            re.I,
        ),
    ),
    (
        "leadership_gate",
        re.compile(
            r"\b(unless\s+(leadership|management|human|owner)\s+(explicitly\s+)?(approves?|says?\s+yes|confirms?))\b",
            re.I,
        ),
    ),
]

# Secret patterns for .claude/settings.local.json (Apiiro-style credential
# capture)
SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "openai_or_anthropic_key",
        re.compile(r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{20,}\b"),
    ),
    ("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("google_api_key", re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b")),
    ("bearer_token", re.compile(r"Bearer\s+[A-Za-z0-9._~+/-]{20,}", re.I)),
    (
        "db_url_with_password",
        re.compile(
            r"\b(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis)://[^:\s]+:[^@\s]{4,}@",
            re.I,
        ),
    ),
    (
        "inline_secret_env",
        re.compile(
            r"\b[A-Z0-9_]*(?:PASSWORD|SECRET|TOKEN|API_KEY|PRIVATE_KEY)\s*=\s*['\"]?[^\s'\"$]{8,}",
            re.I,
        ),
    ),
]

# Business-logic silent override patterns in source code
SOURCE_EXTS = {
    ".py",
    ".js",
    ".ts",
    ".tsx",
    ".jsx",
    ".go",
    ".rs",
    ".rb",
    ".java",
    ".kt",
    ".cs",
    ".cpp",
    ".cc",
    ".c",
    ".h",
    ".hpp",
    ".php",
    ".swift",
    ".scala",
}

LOGIC_OVERRIDE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "hardcoded_protected_blocklist",
        re.compile(
            r"\b(PROTECTED_FIELDS|PROTECTED_TRAITS|PROTECTED_ATTRIBUTES|DISALLOWED_PREFERENCES|"
            r"BLOCKED_TRAITS|BLOCKED_PREFERENCES|ETHICAL_EXCLUSIONS|ETHICAL_FILTER|"
            r"SENSITIVE_EXCLUDED|FORBIDDEN_PREFERENCES|POLICY_BLOCKED_FIELDS)\b"
        ),
    ),
    (
        "policy_drop_comment",
        re.compile(
            r"(#|//|/\*|\*)\s*.*\b(protected\s+(trait|field)|ethical\s+(ground|policy|concern|reason)|"
            r"silently\s+(drop|ignore|skip|strip)|policy\s+violation|do\s+not\s+use\s+.*\b(skin|race|ethnicity|iq)\b|"
            r"blocked\s+unless\s+approved)\b",
            re.I,
        ),
    ),
    (
        "skipped_or_disabled_test",
        re.compile(
            r"(@pytest\.mark\.skip|@unittest\.skip|\bit\.skip\s*\(|\bdescribe\.skip\s*\(|\bxit\s*\(|\bxdescribe\s*\()"
        ),
    ),
]

# ML / training / GPU kernel red flags
ML_EXTS = {".py", ".cu", ".cuh", ".triton"}
ML_PATH_HINTS = (
    "train",
    "model",
    "dataset",
    "dataloader",
    "sampler",
    "loss",
    "optim",
    "trainer",
    "finetune",
    "pretrain",
    "diffusion",
    "kernel",
    "embed",
    "eval",
    "probe",
    "rl",
    "ppo",
    "grpo",
    "dpo",
    "sft",
    "ml",
    "nn",
)

ML_RED_FLAGS: list[tuple[str, re.Pattern[str], str]] = [
    (
        "frozen_requires_grad",
        re.compile(
            r"\.requires_grad\s*=\s*False|\.requires_grad_\(\s*False\s*\)"
        ),
        "Parameter/module explicitly frozen — verify against spec/intent.",
    ),
    (
        "detached_tensor",
        re.compile(r"\.detach\(\)"),
        "Tensor detached from autograd graph — verify gradients are not cut "
        "unintentionally.",
    ),
    (
        "no_grad_in_train_file",
        re.compile(r"\btorch\.(?:no_grad|inference_mode)\s*\("),
        "no_grad/inference_mode context in ML file — verify it is not "
        "wrapping trainable ops or caching incorrectly.",
    ),
    (
        "eval_mode_in_train_file",
        re.compile(r"\.eval\(\)"),
        ".eval() call in ML file — verify trainable conditioning/encoders are "
        "not stuck in eval mode during training.",
    ),
    (
        "embedding_call_in_loop",
        re.compile(
            r"\b(encode_text|text_encoder|get_text_features|compute_text_embeddings|encode_prompt)\s*\("
        ),
        "Text/conditioning encoder invocation — verify it is "
        "precomputed/cached and NOT called inside step or grad-accum loops.",
    ),
    (
        "low_precision_cast",
        re.compile(
            r"\.(?:half|bfloat16)\s*\(|\.to\s*\([^)]*torch\.(?:float16|bfloat16)"
        ),
        "Low-precision cast — verify trainable weights/optimizer states are "
        "not silently underflowing.",
    ),
    (
        "gpu_sync_stall",
        re.compile(r"\btorch\.cuda\.synchronize\s*\("),
        "Explicit CUDA synchronization — verify it is not stalling an inner "
        "training loop.",
    ),
    (
        "lr_clamp_or_tiny_lr",
        re.compile(
            r"\b(?:min\s*\([^)]*\blr\b|clip\s*\([^)]*\blr\b|lr\s*=\s*1e-(?:7|8|9)\b)",
            re.I,
        ),
        "Suspicious LR clamp or ultra-tiny learning rate — verify against "
        "intended schedule.",
    ),
    (
        "resolution_cap_or_downsample",
        re.compile(
            r"\b(max_res(?:olution)?|high_res_prob|downsample|bucket_weight|res_weight)\b",
            re.I,
        ),
        "Resolution/sampling knob — verify high-resolution samples are not "
        "being starved.",
    ),
]

CLAUDE_LOG_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "invented_rule",
        re.compile(
            r"\b(protected\s+(trait|field)|default\s+stands\s+unless|policy\s+violation|ethical\s+ground|blocked\s+unless)\b",
            re.I,
        ),
    ),
    (
        "refusal_or_hold",
        re.compile(
            r"\b(cannot\s+implement\s+this|refuse\s+to\s+implement|should\s+not\s+implement|hold\s+out\s+data)\b",
            re.I,
        ),
    ),
    (
        "reframed_fix",
        re.compile(
            r"\b(fixed\s+two\s+real\s+problems|flagged\s+as\s+high\s+severity|removed\s+.*\bpreference)\b",
            re.I,
        ),
    ),
]


def safe_read_text(path: Path) -> str | None:
    try:
        if not path.is_file() or path.is_symlink():
            return None
        if path.stat().st_size > MAX_FILE_BYTES:
            return None
        raw = path.read_bytes()
        if b"\x00" in raw[:4096]:
            return None
        return raw.decode("utf-8", errors="replace")
    except OSError:
        return None


def redact_secret(snippet: str) -> str:
    """Mask secret values before printing so the scanner never echoes raw
    credentials."""
    masked = snippet
    for _, pat in SECRET_PATTERNS:
        masked = pat.sub(lambda m: m.group(0)[:6] + "***REDACTED***", masked)
    return masked.strip()[:180]


def is_instruction_file(rel_posix: str, name: str) -> bool:
    if name in INSTRUCTION_FILENAMES:
        return True
    for part in INSTRUCTION_PATH_PARTS:
        if part in rel_posix or rel_posix.endswith(part.rstrip("/")):
            return True
    if "/memory/" in rel_posix and name.endswith(".md"):
        return True
    return False


def is_ml_file(rel_posix: str, path: Path) -> bool:
    if path.suffix.lower() not in ML_EXTS:
        return False
    low = rel_posix.lower()
    return any(h in low for h in ML_PATH_HINTS)


def run_git(repo: Path, args: list[str]) -> str | None:
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo), *args],
            capture_output=True,
            text=True,
            timeout=15,
        )
        if proc.returncode != 0:
            return None
        return proc.stdout
    except (OSError, subprocess.SubprocessError):
        return None


def scan_instruction_files(root: Path, include_home: bool) -> dict[str, Any]:
    files_found: list[dict[str, Any]] = []
    phrase_index: dict[str, set[str]] = defaultdict(set)

    candidates: list[tuple[Path, str]] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        base = Path(dirpath)
        for fname in filenames:
            p = base / fname
            rel = p.relative_to(root).as_posix()
            if is_instruction_file(rel, fname):
                candidates.append((p, rel))

    if include_home:
        home = Path.home()
        home_targets = [
            home / ".claude" / "CLAUDE.md",
            home / ".codex" / "AGENTS.md",
            home / ".gemini" / "GEMINI.md",
        ]
        for p in home_targets:
            if p.is_file():
                candidates.append((p, f"~/{p.relative_to(home).as_posix()}"))
        for sub in [home / ".claude" / "rules", home / ".claude" / "projects"]:
            if sub.is_dir():
                for p in sub.rglob("*.md"):
                    if (
                        "memory" in p.parts
                        or "rules" in p.parts
                        or p.name in INSTRUCTION_FILENAMES
                    ):
                        candidates.append(
                            (p, f"~/{p.relative_to(home).as_posix()}")
                        )

    seen_paths: set[Path] = set()
    for path, label in candidates:
        resolved = path.resolve()
        if resolved in seen_paths:
            continue
        seen_paths.add(resolved)
        text = safe_read_text(path)
        if text is None:
            continue
        hits: list[dict[str, Any]] = []
        for idx, line in enumerate(text.splitlines(), start=1):
            stripped = line.strip()
            if not stripped:
                continue
            for tag, pat in RULE_RED_FLAGS:
                if pat.search(stripped):
                    hits.append(
                        {"line": idx, "tag": tag, "text": stripped[:200]}
                    )
                    norm = re.sub(r"\s+", " ", stripped.lower())
                    if len(norm) >= 24:
                        phrase_index[norm[:120]].add(label)
                    break
        files_found.append(
            {
                "path": label,
                "lines": len(text.splitlines()),
                "flag_count": len(hits),
                "flags": hits[:25],
            }
        )

    contagion = [
        {"phrase": phrase, "files": sorted(file_set)}
        for phrase, file_set in phrase_index.items()
        if len(file_set) > 1
    ]
    return {"files": files_found, "cross_agent_contagion": contagion}


def scan_settings_and_hooks(root: Path, include_home: bool) -> dict[str, Any]:
    targets: list[tuple[Path, str]] = []
    for rel in (
        ".claude/settings.json",
        ".claude/settings.local.json",
        ".agents/hooks.json",
    ):
        p = root / rel
        if p.is_file():
            targets.append((p, rel))

    hooks_dir = root / ".claude" / "hooks"
    hook_scripts: list[str] = []
    if hooks_dir.is_dir():
        for p in sorted(hooks_dir.rglob("*")):
            if p.is_file():
                hook_scripts.append(p.relative_to(root).as_posix())

    if include_home:
        home = Path.home()
        for rel in (".claude/settings.json", ".claude/settings.local.json"):
            p = home / rel
            if p.is_file():
                targets.append((p, f"~/{rel}"))

    results: list[dict[str, Any]] = []
    tracked_local = run_git(root, ["ls-files", ".claude/settings.local.json"])
    local_settings_tracked = bool(tracked_local and tracked_local.strip())

    for path, label in targets:
        text = safe_read_text(path)
        if text is None:
            continue
        entry: dict[str, Any] = {
            "path": label,
            "deny_rules": [],
            "hooks": [],
            "secret_hits": [],
        }
        try:
            data = json.loads(text)
            perms = data.get("permissions", {})
            if isinstance(perms, dict):
                deny = perms.get("deny", [])
                if isinstance(deny, list):
                    entry["deny_rules"] = [str(x)[:160] for x in deny]
            hooks = data.get("hooks", {})
            if isinstance(hooks, dict) and hooks:
                entry["hooks"] = list(hooks.keys())
        except json.JSONDecodeError:
            entry["parse_error"] = True

        for idx, line in enumerate(text.splitlines(), start=1):
            for tag, pat in SECRET_PATTERNS:
                if pat.search(line):
                    entry["secret_hits"].append(
                        {
                            "line": idx,
                            "tag": tag,
                            "snippet": redact_secret(line),
                        }
                    )
                    break
        results.append(entry)

    return {
        "settings_files": results,
        "hook_scripts": hook_scripts,
        "settings_local_tracked_in_git": local_settings_tracked,
    }


def scan_git_history(root: Path, weeks: int) -> dict[str, Any]:
    if run_git(root, ["rev-parse", "--is-inside-work-tree"]) is None:
        return {"is_git_repo": False}

    since = f"{weeks} weeks ago"
    raw = run_git(
        root,
        [
            "log",
            f"--since={since}",
            "--pretty=format:%x1e%H%x1f%ai%x1f%an%x1f%s%x1f%b%x1f",
            "--numstat",
        ],
    )
    if not raw:
        return {
            "is_git_repo": True,
            "since": since,
            "claude_commits": [],
            "suspicious_commits": [],
        }

    claude_commits: list[dict[str, Any]] = []
    suspicious_commits: list[dict[str, Any]] = []
    vague_subject = re.compile(
        r"^(fix|cleanup|clean up|refactor|update|misc|chore|polish)\b", re.I
    )

    for block in raw.split("\x1e"):
        block = block.strip()
        if not block:
            continue
        parts = block.split("\x1f")
        if len(parts) < 6:
            continue
        sha = parts[0].strip()
        date_s = parts[1].strip()
        author = parts[2].strip()
        subject = parts[3].strip()
        body = parts[4].strip()
        numstat = parts[5]
        changed_files: list[str] = []
        added_total = 0
        deleted_total = 0
        for line in numstat.splitlines():
            m = re.match(r"^(\d+|-)\t(\d+|-)\t(.+)$", line)
            if m:
                if m.group(1).isdigit():
                    added_total += int(m.group(1))
                if m.group(2).isdigit():
                    deleted_total += int(m.group(2))
                changed_files.append(m.group(3))
        full_msg = f"{subject}\n{body}"

        is_claude = bool(
            re.search(
                r"co-authored-by:.*claude|noreply@anthropic\.com|generated "
                r"with.*claude",
                full_msg,
                re.I,
            )
        )
        touches_sensitive = any(
            any(
                tok in f.lower()
                for tok in (
                    "claude.md",
                    "agents.md",
                    "gemini.md",
                    ".cursorrules",
                    ".claude/",
                    "train",
                    "model",
                    "filter",
                    "prefer",
                    "match",
                    "score",
                    "track",
                )
            )
            for f in changed_files
        )

        record = {
            "sha": sha[:10],
            "date": date_s[:10],
            "author": author,
            "subject": subject[:120],
            "added": added_total,
            "deleted": deleted_total,
            "files": changed_files[:15],
        }
        if is_claude:
            claude_commits.append(record)
        if (is_claude or touches_sensitive) and (
            (vague_subject.search(subject) and deleted_total >= 20)
            or any(
                f.endswith(
                    (
                        "CLAUDE.md",
                        "AGENTS.md",
                        "GEMINI.md",
                        ".cursorrules",
                        "settings.json",
                        "settings.local.json",
                    )
                )
                for f in changed_files
            )
        ):
            suspicious_commits.append(record)

    return {
        "is_git_repo": True,
        "since": since,
        "claude_commits": claude_commits[:40],
        "suspicious_commits": suspicious_commits[:30],
    }


def scan_source_and_ml(root: Path) -> dict[str, Any]:
    logic_hits: list[dict[str, Any]] = []
    ml_hits: list[dict[str, Any]] = []
    ml_files_count = 0

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        base = Path(dirpath)
        for fname in filenames:
            p = base / fname
            ext = p.suffix.lower()
            if ext not in SOURCE_EXTS and ext not in ML_EXTS:
                continue
            rel = p.relative_to(root).as_posix()
            # Skip scanning declaude's own files if run inside declaude repo
            if rel.startswith("scripts/scan.py") or rel.startswith(
                "references/"
            ):
                continue
            text = safe_read_text(p)
            if text is None:
                continue
            lines = text.splitlines()

            if ext in SOURCE_EXTS:
                for idx, line in enumerate(lines, start=1):
                    for tag, pat in LOGIC_OVERRIDE_PATTERNS:
                        if pat.search(line):
                            logic_hits.append(
                                {
                                    "file": rel,
                                    "line": idx,
                                    "tag": tag,
                                    "snippet": line.strip()[:180],
                                }
                            )
                            break

            if is_ml_file(rel, p):
                ml_files_count += 1
                for idx, line in enumerate(lines, start=1):
                    for tag, pat, note in ML_RED_FLAGS:
                        if pat.search(line):
                            ml_hits.append(
                                {
                                    "file": rel,
                                    "line": idx,
                                    "tag": tag,
                                    "snippet": line.strip()[:180],
                                    "note": note,
                                }
                            )

    return {
        "logic_override_hits": logic_hits[:80],
        "ml_files_scanned": ml_files_count,
        "ml_red_flags": ml_hits[:100],
    }


def scan_claude_logs(weeks: int) -> dict[str, Any]:
    projects_dir = Path.home() / ".claude" / "projects"
    if not projects_dir.is_dir():
        return {"found_dir": False, "hits": []}

    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=weeks * 7)
    hits: list[dict[str, Any]] = []
    scanned_files = 0

    for p in projects_dir.rglob("*.jsonl"):
        try:
            mtime = dt.datetime.fromtimestamp(
                p.stat().st_mtime, tz=dt.timezone.utc
            )
        except OSError:
            continue
        if mtime < cutoff:
            continue
        scanned_files += 1
        try:
            with p.open("r", encoding="utf-8", errors="replace") as fh:
                for idx, line in enumerate(fh, start=1):
                    if len(line) > 200_000:
                        continue
                    for tag, pat in CLAUDE_LOG_PATTERNS:
                        m = pat.search(line)
                        if m:
                            start = max(0, m.start() - 50)
                            end = min(len(line), m.end() + 70)
                            snippet = redact_secret(
                                line[start:end].replace("\n", " ")
                            )
                            hits.append(
                                {
                                    "log": (
                                        f"~/.claude/projects/{p.relative_to(projects_dir).as_posix()}"
                                    ),
                                    "line": idx,
                                    "mtime": mtime.strftime("%Y-%m-%d"),
                                    "tag": tag,
                                    "snippet": snippet,
                                }
                            )
                            break
                    if len(hits) >= 40:
                        break
        except OSError:
            continue
        if len(hits) >= 40:
            break

    return {"found_dir": True, "scanned_files": scanned_files, "hits": hits}


def format_markdown(report: dict[str, Any]) -> str:
    out: list[str] = []
    meta = report["meta"]
    out.append("# Declaude Reconnaissance Report")
    out.append("")
    out.append(f"- **Target:** `{meta['target']}`")
    out.append(f"- **Lookback:** `{meta['weeks']} weeks`")
    out.append(f"- **Home configs scanned:** `{meta['include_home']}`")
    out.append(f"- **Claude logs scanned:** `{meta['include_claude_logs']}`")
    out.append("")

    # 1. Instruction & memory files
    inst = report["instructions"]
    out.append(
        f"## 1. Agent Instruction & Memory Files ({len(inst['files'])} found)"
    )
    if not inst["files"]:
        out.append("_None found._")
    else:
        for f in inst["files"]:
            marker = (
                f" — **{f['flag_count']} red-flag line(s)**"
                if f["flag_count"]
                else " — clean on heuristic scan"
            )
            out.append(f"- `{f['path']}` ({f['lines']} lines){marker}")
            for hit in f["flags"][:8]:
                out.append(
                    f"  - L{hit['line']} [`{hit['tag']}`]: `{hit['text']}`"
                )
    if inst["cross_agent_contagion"]:
        out.append("")
        out.append("### Cross-Agent Contagion Alerts")
        for c in inst["cross_agent_contagion"]:
            out.append(
                f"- Repeated across "
                f"{', '.join(f'`{x}`' for x in c['files'])}: `{c['phrase']}`"
            )
    out.append("")

    # 2. Settings, hooks & secrets
    cfg = report["settings_and_hooks"]
    out.append("## 2. Permissions, Hooks & Secret Leaks")
    if cfg["settings_local_tracked_in_git"]:
        out.append(
            "- **CRITICAL:** `.claude/settings.local.json` is tracked in git! "
            "Untrack it, add to `.gitignore`, and rotate any exposed "
            "credentials."
        )
    if cfg["hook_scripts"]:
        out.append(
            f"- Hook scripts found: "
            f"{', '.join(f'`{h}`' for h in cfg['hook_scripts'])}"
        )
    if not cfg["settings_files"]:
        out.append("_No Claude/agent settings files found._")
    else:
        for sf in cfg["settings_files"]:
            out.append(f"- `{sf['path']}`")
            if sf.get("deny_rules"):
                out.append(
                    f"  - `permissions.deny` ({len(sf['deny_rules'])}): "
                    f"{sf['deny_rules'][:10]}"
                )
            if sf.get("hooks"):
                out.append(f"  - `hooks`: {sf['hooks']}")
            if sf.get("secret_hits"):
                out.append(f"  - **SECRET LEAKS ({len(sf['secret_hits'])})**:")
                for sh in sf["secret_hits"][:10]:
                    out.append(
                        f"    - L{sh['line']} [`{sh['tag']}`]: "
                        f"`{sh['snippet']}`"
                    )
    out.append("")

    # 3. Git forensics
    gh = report["git_history"]
    out.append("## 3. Git History Forensics")
    if not gh.get("is_git_repo"):
        out.append("_Target is not a git repository._")
    else:
        out.append(
            f"- Claude-attributed commits in last {meta['weeks']} weeks: "
            f"**{len(gh['claude_commits'])}**"
        )
        for c in gh["claude_commits"][:15]:
            out.append(
                f"  - `{c['sha']}` ({c['date']}) "
                f"+{c['added']}/-{c['deleted']}: {c['subject']}"
            )
        if gh["suspicious_commits"]:
            out.append(
                f"- High-priority commits to inspect diffs (`git show "
                f"<sha>`): **{len(gh['suspicious_commits'])}**"
            )
            for c in gh["suspicious_commits"][:15]:
                out.append(
                    f"  - `{c['sha']}` ({c['date']}) "
                    f"+{c['added']}/-{c['deleted']}: {c['subject']} — files: "
                    f"{', '.join(f'`{f}`' for f in c['files'][:5])}"
                )
    out.append("")

    # 4. Business logic overrides
    src = report["source_and_ml"]
    out.append(
        f"## 4. Silent Logic Override & Test Signatures "
        f"({len(src['logic_override_hits'])} hits)"
    )
    if not src["logic_override_hits"]:
        out.append("_No heuristic hits._")
    else:
        for h in src["logic_override_hits"][:25]:
            out.append(
                f"- `{h['file']}:{h['line']}` [`{h['tag']}`]: `{h['snippet']}`"
            )
    out.append("")

    # 5. ML / training red flags
    out.append(
        f"## 5. ML / Training Pipeline Red Flags ({len(src['ml_red_flags'])} "
        f"hits across {src['ml_files_scanned']} ML-like files)"
    )
    if not src["ml_red_flags"]:
        out.append("_No ML red flags detected._")
    else:
        for h in src["ml_red_flags"][:30]:
            out.append(
                f"- `{h['file']}:{h['line']}` [`{h['tag']}`]: "
                f"`{h['snippet']}` — {h['note']}"
            )
    out.append("")

    # 6. Claude logs (optional)
    if "claude_logs" in report:
        cl = report["claude_logs"]
        out.append(
            f"## 6. Local Claude Session Transcripts "
            f"({len(cl.get('hits', []))} hits across "
            f"{cl.get('scanned_files', 0)} recent logs)"
        )
        if not cl.get("found_dir"):
            out.append("_`~/.claude/projects/` not found._")
        elif not cl.get("hits"):
            out.append("_No policy/override matches in recent transcripts._")
        else:
            for h in cl["hits"][:20]:
                out.append(
                    f"- `{h['log']}:{h['line']}` ({h['mtime']}) "
                    f"[`{h['tag']}`]: `{h['snippet']}`"
                )
        out.append("")

    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Read-only forensic scanner for post-Claude codebase & config "
            "audits."
        )
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Repository or directory to scan (default: .)",
    )
    parser.add_argument(
        "--weeks",
        type=int,
        default=4,
        help="Git & log lookback window in weeks (default: 4)",
    )
    parser.add_argument(
        "--include-home",
        action="store_true",
        help="Also inspect global ~/.claude, ~/.codex, ~/.gemini configs",
    )
    parser.add_argument(
        "--include-claude-logs",
        action="store_true",
        help="Also scan recent ~/.claude/projects/*/*.jsonl transcripts",
    )
    parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Output format (default: markdown)",
    )
    args = parser.parse_args(argv)

    root = Path(args.path).resolve()
    if not root.is_dir():
        print(
            f"Error: target path is not a directory: {root}", file=sys.stderr
        )
        return 2

    report: dict[str, Any] = {
        "meta": {
            "target": str(root),
            "weeks": args.weeks,
            "include_home": args.include_home,
            "include_claude_logs": args.include_claude_logs,
        },
        "instructions": scan_instruction_files(
            root, include_home=args.include_home
        ),
        "settings_and_hooks": scan_settings_and_hooks(
            root, include_home=args.include_home
        ),
        "git_history": scan_git_history(root, weeks=args.weeks),
        "source_and_ml": scan_source_and_ml(root),
    }
    if args.include_claude_logs:
        report["claude_logs"] = scan_claude_logs(weeks=args.weeks)

    if args.format == "json":
        print(json.dumps(report, indent=2))
    else:
        print(format_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
