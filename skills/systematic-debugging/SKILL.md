---
name: systematic-debugging
description: Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes
---

# Systematic Debugging

**Iron Law:** NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST. Symptom fixes are failure. Complete each phase before moving to the next.

Use for any bug, test failure, training/runtime anomaly, performance regression, or build/integration failure — especially under time pressure or after a failed fix attempt.

## Phase 1: Root Cause Investigation

Before proposing any fix:
1. **Read errors completely:** Full stack trace, line numbers, file paths, warnings, exit codes.
2. **Reproduce reliably:** Identify exact steps and confirm whether it triggers deterministically. If not reproducible, gather more data instead of guessing.
3. **Check recent changes:** `git diff`, recent commits, dependency/config/environment changes.
4. **Instrument suspected boundaries (multi-component systems):** For pipelines (data loader → model → loss, API → service → DB, CI → build), log inputs, outputs, and config at the **suspected** boundaries, run once to isolate which component fails, then inspect that component.
5. **Trace data flow backward:** Find where the bad value originates (see [root-cause-tracing.md](root-cause-tracing.md)) and fix at the source, not the symptom.

## Phase 2: Pattern Analysis

1. **Find working examples:** Locate similar working code or reference implementations in the repo and read them completely (do not skim).
2. **Diff working vs. broken:** List every difference — config, shapes/dtypes, dependencies, ordering, environment — without assuming "that can't matter."

## Phase 3: Hypothesis & Minimal Test

1. **State one specific hypothesis:** "X is the root cause because Y."
2. **Test minimally:** Change one variable at a time. Never stack multiple speculative fixes.
3. **Evaluate:** Confirmed → Phase 4. Refuted → revert the probe and form a new hypothesis. If you don't understand X, say so and research more.

## Phase 4: Fix & Verify

1. **Write a failing reproduction first:** Simplest unit test or standalone repro script that fails on the bug before the fix.
2. **Implement one targeted fix:** Address only the root cause — no bundled refactoring or "while I'm here" edits.
3. **Verify:** Run the reproduction and nearby tests via `verification-before-completion`.
4. **3-strike stop:** Count failed fix attempts. If **3+ fixes fail**, **STOP**. Do not attempt Fix #4. Question the underlying assumptions and design (is shared state, coupling, or the approach itself broken?) and discuss with the user before proceeding (or stop and report if non-interactive).

## When Investigation Shows an External / Environmental Cause

If the cause is genuinely external or timing-dependent, document what you investigated, add targeted handling (retry, timeout, clear error), and add diagnostic logging.

## Supporting References

- [root-cause-tracing.md](root-cause-tracing.md) — trace bad values backward through the call stack
- [defense-in-depth.md](defense-in-depth.md) — add boundary validation after finding root cause
- [condition-based-waiting.md](condition-based-waiting.md) — replace arbitrary sleeps with condition polling
