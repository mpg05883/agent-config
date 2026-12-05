---
name: figure-it-out
description: "Run a large, ambiguous, or unattended effort through a baseline verification harness, measured experiments, and an auditable decision log."
disable-model-invocation: true
---

# Figure It Out

Design an auditable execution playbook when no narrower workflow fits: a large migration, an ambitious multi-part refactor, or unattended work a human reviews after stepping away. Track phases in the runtime's task list, or in the decision log if no task tool exists.

## Phase A: Frame

Ground first, then commit. State:
- **Definition of done** as a falsifiable predicate.
- **Quantified scope** (rough units, effort, and surfaced blockers).
- **External gates** (soaks, human sign-offs). Treat external sign-offs as unresolved until actually obtained; a local stand-in never satisfies them.
- **Rigor level** (gates and artifacts, not "try harder") — high for one-way doors and wide blast radius, lighter for reversible steps.
- **Unattended check:** Before a multi-hour or unattended run, present framing/tradeoffs once and confirm permission/sandbox mode so the run does not stall on approval prompts. Reversible work otherwise proceeds without blocking on the human.

## Phase B: Design the Workflow

- **Harness before features.** Decompose into atomic, independently landable units ordered riskiest-unknown-first. Build the verification harness and capture the pre-change baseline before editing code so checks read as old vs new.
- **Validate the gate.** A gate counts only once its first run shows what it bound to, how many items ran vs expected, each step's exit code, and (where safely reversible) a planted failure turning it red.
- **One-way doors only.** Use `codebase-design` and `blast-radius` for consequential interface or impact decisions (or `roundtable` when multi-perspective critique is warranted). No second design round over a settled design.
- **Separate per worker, then lock.** Parallelize only across clean seams using `using-git-worktrees`. Separate shared runtime resources (stores, virtualenvs, test DBs, ports) per worker before adding locks.
- Write the phase list down so a human can review it.

## Phase C: Run the Hypothesis Loop

Verify each unit before starting the next:
1. State the hypothesis, make the smallest change, and measure against the predicate on the real artifact (never a self-report).
2. Keep the change if it advances; if it regresses, restore **only the experiment's owned changes** (preserving pre-existing edits).
3. Route unexpected failures through `systematic-debugging`.
4. Grade every check strictly as `VERIFIED`, `NOT VERIFIED`, or `INCONCLUSIVE` (`INCONCLUSIVE` is never a pass).

## Phase D: Audit Trail

Log decision points, pivots, reverts, and verified units as each lands via `show-me-your-work` (`decisions.tsv`). Commit the trail when the work is ambitious enough that a reviewer needs it to trust the result.

## Phase E: Verify and Hand Back

1. Run `verification-before-completion` against the Phase A predicate on the real product.
2. Run the independent read-only review required by `AGENTS.md` (e.g., `code-review`) for non-trivial code.
3. Encode any recurring correction as a gate, lint rule, type check, or script.
4. Lead the final reply with `Done:` followed by the designed playbook, decision-trail path, verified predicate state, and any open items.
