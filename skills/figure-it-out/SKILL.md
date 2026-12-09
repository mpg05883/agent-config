---
name: figure-it-out
description: "Run a large, ambiguous, or unattended effort through a baseline verification harness, measured experiments, and an auditable decision log."
disable-model-invocation: true
---

# Figure It Out

Auditable execution playbook for large migrations, ambitious refactors, or unattended runs a human reviews later.

## 1. Frame
State up front:
- **Definition of done:** a falsifiable predicate.
- **Quantified scope & external gates:** rough units, blockers, and external sign-offs (a local stand-in never satisfies an external sign-off).
- **Unattended check:** Before a multi-hour or unattended run, present framing/tradeoffs once and confirm permission/sandbox mode so it won't stall on prompts (no per-section pauses after that up-front confirmation).

## 2. Harness Before Edits
- Decompose into atomic, independently landable units ordered riskiest-unknown-first.
- Build the verification harness and capture the pre-change baseline before editing code.
- **Validate the gate:** A gate counts only once its first run shows what it bound to, items run vs expected, exit codes, and (where reversible) a planted failure turning it red.
- Use `codebase-design` / `blast-radius` (or read [roundtable](../roundtable/SKILL.md) when multi-model critique is requested) for one-way doors only, and `using-git-worktrees` for isolated parallel seams (separate shared stores/ports/envs before adding locks).

## 3. Hypothesis Loop & Decision Log
For each unit:
1. State hypothesis, make the smallest change, and measure against the real artifact (never self-report).
2. Keep if it advances; if it regresses, revert **only the experiment's owned edits** (preserve pre-existing changes). Route unexpected failures through `systematic-debugging`.
3. Grade every check strictly: `VERIFIED`, `NOT VERIFIED`, or `INCONCLUSIVE` (`INCONCLUSIVE` is never a pass).
4. Append a row to `decisions.tsv` (tab-separated columns: `ts`, `phase`, `decision`, `why`, `evidence`, `result`; append-only, pointer evidence only — read [show-me-your-work](../show-me-your-work/SKILL.md) for escaping rules and `scripts/log.py`).

## 4. Verify & Hand Back
Run `verification-before-completion` against the Phase 1 predicate, run independent `code-review` for non-trivial code, and lead with `Done:` followed by the decision-log path, verified predicate state, and open items.
