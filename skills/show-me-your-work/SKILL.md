---
name: show-me-your-work
description: "Keep an append-only TSV decision trail (ts, phase, decision, why, evidence, result) for long-running or unattended work."
disable-model-invocation: true
---

# Show Me Your Work

Keep one canonical append-only TSV log (`decisions.tsv` in the work dir, or `.audit/<task-slug>.tsv` for parallel efforts — add `/.audit` to `<git-common-dir>/info/exclude` when kept local). Local by default; commit only when a reviewer needs the trail to trust the result.

## Schema & Escaping

Copy `references/decision-log-template.tsv` (or write the header row):
`ts	phase	decision	why	evidence	result`

- **ts:** UTC ISO8601 timestamp.
- **phase:** phase/workstream (`start` reserved for session resume).
- **decision / why:** single-line plain English.
- **evidence:** pointer only (`commit SHA`, `file:line`, run ID, or log path — never prose).
- **result:** observable outcome (`tests green`, `reverted`, `loss=0.42`, `INCONCLUSIVE`, `open`).

Run `python "<SKILL_DIR>/scripts/log.py" <logfile> <phase> <decision> <why> <evidence> <result>` using the resolved absolute path to `<SKILL_DIR>` (do not pass literal `~` to `python.exe` on Windows). For PowerShell 5.1 callers with empty fields or embedded quotes, pipe JSON via `python "<SKILL_DIR>/scripts/log.py" --json <logfile>` (`{"phase","decision","why","evidence","result"}`). `log.py` stamps UTC `ts`, strips all line-break/tab/NUL separators, checks leading-whitespace-trimmed cells for formula prefixes (`=`, `+`, `-`, `@`, `"`), ensures a trailing newline, and acquires an exclusive file lock for concurrent writers (`scripts/log.sh` is a single-writer Unix/Git Bash fallback).

## Logging Rules

- Log decision points and checkpoints only (forks, completed verified units, pivots/reverts with triggers, blockers, fixed gates) — skip trivial actions.
- **Append-only:** Never edit or delete prior rows. Supersede wrong calls with a new row and a resolving pointer.
- **Resuming:** Read the last rows and append a `start` row noting the prior `ts` range in `why` and this session/agent in `evidence`.
- Keep guards, wrappers, or gate inputs in a committed or durable path, not ephemeral session scratch.

## Before Handing Back

Spot-check that every row's evidence pointer resolves and matches actual tool outputs/git history; append a superseding row for any gap. For high-stakes unattended runs, include the trail in your independent `code-review` pass so weak evidence or skipped checks are flagged.
