# Root Cause Tracing

## Overview

Bugs often manifest deep in the call stack (file created in wrong location, invalid tensor shape downstream, config missing at runtime). Your instinct is to fix where the error appears, but that's treating a symptom.

**Core principle:** Trace backward through the call chain until you find the original trigger, then fix at the source.

## When to Use

- Error happens deep in execution (not at entry point)
- Stack trace shows long call chain
- Unclear where invalid data originated
- Need to find which test or upstream function triggers the problem

## The Tracing Process

1. **Observe the Symptom:** Capture the exact error, path, or bad value.
2. **Find Immediate Cause:** Identify the exact line that directly fails.
3. **Ask: What Called This?** Walk up the call chain one frame at a time.
4. **Inspect Values at Each Frame:** Find where the invalid value first appeared.
5. **Fix at Source + Add Defense-in-Depth:** Fix the original trigger, then add boundary validation so it cannot silently recur.

## Adding Stack Traces

When you can't trace manually, add temporary instrumentation right *before* the failing operation (e.g., `traceback.print_stack()` in Python or `console.error(new Error().stack)` in JS/TS) and include inputs, cwd, and relevant env/config state.

**NEVER fix just where the error appears.** Trace back to find the original trigger.
