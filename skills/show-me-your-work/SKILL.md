---
name: show-me-your-work
description: "Keep a reviewable decision trail for long-running or unattended work: a TSV log with one row per decision (what, why, evidence, result). Local by default; commit it when a reviewer needs the trail to trust the result. Use for /show-me-your-work, autonomous or multi-phase runs, or work a human reviews after stepping away."
---

# Show me your work

Keep one canonical log.

## The format

A single TSV file, one row per decision. Cells stay single-line. Evidence is a pointer, not prose.

Copy `references/decision-log-template.tsv` (the header row) to start a clean log. Columns:

- **ts.** ISO8601 timestamp.
- **phase.** The phase or workstream.
- **decision.** What was chosen or done, one line.
- **why.** The reason in plain words.
- **evidence.** A link or path that proves it: commit SHA, `file:line`, run ID, or an artifact/log path. Never a paragraph.
- **result.** The outcome or predicate state: `tests green`, `reverted`, `loss=0.42`, `INCONCLUSIVE`, `open`.

An example, plain-spoken so a reviewer reads it at a glance:

```
ts	phase	decision	why	evidence	result
2026-05-24T09:02:00Z	frame	counted the work first, 6 modules and 3 datasets	wanted to know the size before starting a long run	commit 3a9f1c2	found 2 schema mismatches to sort out first
2026-05-24T09:40:00Z	baseline	ran 20-step smoke test before refactoring	capture baseline loss and timing to compare after refactor	logs/smoke_base.txt	loss=2.14, 18s on cpu
2026-05-24T11:15:00Z	refactor	extracted dataset loader without changing output shapes	keep the change small and behavior identical	commit 7c21e0a, tests/test_loader.py	tests pass, smoke loss matches 2.14
```

## Logging a row

Write each entry the way you'd tell a teammate what you did. Plain words, concrete actions, no filler.

On Unix/Git Bash, use `scripts/log.sh <logfile> <phase> <decision> <why> <evidence> <result>` in this skill's directory. It stamps `ts`, writes the header on first use, strips stray tabs/newlines, and prefixes any cell starting with `=`, `+`, `-`, `@`, or `"` with a single quote. On PowerShell or where bash isn't handy, append a sanitized single-line tab-separated row with UTC ISO8601 `ts` following those same escaping rules.

Log decision points and checkpoints, not every action: a fork chosen, a unit completed with its verification result, a pivot or revert with its trigger, a blocker surfaced, a gate fixed. For loop runs, one row per iteration. Skip the trivial and self-evident.

When a new agent session resumes an existing log, first read its last rows and append a `start` row whose `why` notes the `ts` range of prior rows and whose `evidence` names this session/agent. Use phase `start` for nothing else.

## Where it lives

By default the log is a working artifact, not committed. Keep it at `decisions.tsv` in the work dir, or `.audit/<task-slug>.tsv` when several efforts run at once, and leave it out of git.

Commit it only when the work is ambitious enough that a reviewer needs the trail to trust the result.

## Rules

- Append-only. A wrong call gets a new row that supersedes it. Never edit or delete history.
- Prefer evidence produced by committed scripts over hand-made one-offs.
- Keep anything a later step or a rerun needs (a guard, wrapper, or gate input) in a committed or out-of-session location, not session scratch.

## Audit the log before handing back

At the end of the run, before handing back, verify the log told the truth against the session's actual tool outputs, git history, and generated artifacts:

- Check that every row maps to a real decision or action.
- Check that each row's evidence path/commit resolves and shows what the row claims.
- If a fork, pivot, or abandoned approach shaped the work but isn't logged, add it.

Correct the log, not the story. Never edit or remove an earlier row — append a superseding row with what actually happened and a resolving pointer.

## Independent review of the trail

Before handing back a long or unattended run, have an independent read-only reviewer (fresh subagent or separate CLI, never self-review) read the audit trail and flag:

- Decisions logged with weak or absent evidence.
- Verification steps skipped or claimed without proof.
- Choices that look risky in hindsight (premature, scope-creeping, papering over a symptom).
- Gaps a human would miss on a casual skim.

End your handback with an **Attention** section naming the reviewer (`reviewed by <model/agent>`) followed by each flag pointing to specific rows (or `No flags`).

## Reviewing the trail

Read top to bottom, follow the evidence pointers, spot-check. GitHub renders a committed TSV as a table. `column -s$'\t' -t decisions.tsv` renders it in a terminal.
