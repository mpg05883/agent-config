# Defense-in-Depth Validation

## Overview

After fixing a bug caused by invalid data or state, add validation at the **trust boundary that failed** plus a regression test — and add secondary checks only where a distinct failure mode or bypass path genuinely exists. Avoid scattering redundant `try/except` blocks on trusted internal paths (which creates slop that `deslop` removes).

## Layers (Apply Only Where Justified)

1. **Entry Point / Trust Boundary:** Reject invalid external input, missing paths, wrong tensor shapes/dtypes, or bad config values at the boundary that failed.
2. **Core Invariant Assertion:** Assert critical domain invariants inside the consuming function only if multiple callers can bypass Layer 1.
3. **Environment Guard:** Block dangerous operations in the wrong context (e.g., refusing writes outside temp dirs during tests, or refusing full training/SLURM runs during smoke tests).
4. **Diagnostic Logging:** Log inputs, shapes, and paths right before risky operations when failures would otherwise be opaque.

## Applying the Pattern

1. Trace the data flow from origin to failure.
2. Place the primary check at the boundary that actually failed and add a regression test.
3. Add an inner guard only if another real caller can reach the bug without crossing Layer 1.
