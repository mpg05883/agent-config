# Defense-in-Depth Validation

## Overview

When you fix a bug caused by invalid data, adding validation at one place feels sufficient. But that single check can be bypassed by different code paths, refactoring, or mocks.

**Core principle:** Validate at EVERY layer data passes through. Make the bug structurally impossible.

## The Four Layers

1. **Layer 1 — Entry Point Validation:** Reject obviously invalid input at the boundary (missing paths, wrong shapes/dtypes, invalid config values).
2. **Layer 2 — Core Logic Validation:** Assert invariants inside the function or module that consumes the data.
3. **Layer 3 — Environment Guards:** Prevent dangerous operations in specific contexts (e.g., refusing writes outside temp dirs during tests, refusing full training/SLURM runs during smoke tests).
4. **Layer 4 — Diagnostic Instrumentation:** Log enough context (inputs, shapes, paths, stack) right before risky operations so future failures are immediately traceable.

## Applying the Pattern

1. Trace the data flow from origin to failure.
2. Map all checkpoints data passes through.
3. Add validation at each layer.
4. Verify each layer independently (try bypassing Layer 1 and confirm Layer 2 catches it).
