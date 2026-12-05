---
name: tdd
description: "Use for pure/deterministic code (dataset transforms, masking, collate functions, loss functions, metrics, and behavior-preserving refactors) or when the user explicitly asks for TDD, a failing test, or a regression test. Skip for exploratory training loops, throwaway prototypes, or expensive/integration-heavy runs."
---

# TDD (Pure & Deterministic Code)

When fixing a bug or implementing pure/deterministic logic with a cheap local test path, make the intended behavior executable before changing production code. The goal is a focused test that fails before the change and passes after it.

## Scope

- **Use for:** dataset transforms, tokenization/preprocessing, masking, collate functions, samplers, loss functions, metrics, serialization/checkpoint helpers, and behavior-preserving refactors.
- **Skip for:** exploratory training loops, throwaway prototypes, stochastic convergence checks, or anything requiring GPUs, full datasets, brittle mocks, or heavy harness setup. Use `verification-before-completion` and lightweight smoke checks instead.

Prefer no new test over a bad test. A bad test mostly tests mocks, mirrors the implementation formula (tautological), depends on timing or unrelated global state, or needs expensive infrastructure for a small change.

## Workflow

1. **Understand the behavior or bug.** Identify the intended contract (expected values from an independent worked example or mathematical property — never recomputed the same way as the implementation), current behavior, and smallest observable reproduction.
2. **Choose the narrowest executable check.** Prefer a fast CPU unit/regression test on tiny synthetic inputs (e.g., unequal tensor dimensions like `B=3, T=5, C=7` plus `B=1` to catch silent broadcasting). If no practical test path is obvious, do not build a heavy harness just to satisfy the workflow.
3. **Write the failing test first.** Add the smallest focused test that encodes intended behavior through the public interface.
4. **Run the new test before fixing/implementing.** Confirm it fails for the intended reason. Quote the failure content, not just the assertion line: an import error, an empty result, and the predicted mismatch all print red, and only the last one proves the test measures the right thing.
5. **Implement the minimal change.** Make the smallest change that satisfies the intended behavior while preserving nearby contracts.
6. **Rerun the test.** Confirm the new test passes and nearby tests stay green.

## Guardrails

- Do not change tests merely to match a wrong implementation.
- Do not weaken existing assertions unless the expected behavior has genuinely changed and the reason is clear.
- Keep regression tests focused. Avoid broad fixture churn or unrelated coverage expansion.
- Make tests deterministic (explicit seeds/generators) where randomness is involved.

## Final Response

Report the evidence, not just the outcome:

- Name the failing-before test or check and quote the trimmed failure output.
- Name the passing-after test run and any nearby validation performed.
- If failing-before evidence could not be demonstrated (e.g., exploratory code skipped by scope), state why and name the closest verification check used instead.
