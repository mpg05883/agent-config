# Condition-Based Waiting

## Overview

Flaky tests often guess at timing with arbitrary delays (`sleep`, `setTimeout`). This creates race conditions where tests pass on fast machines but fail under load.

**Core principle:** Wait for the actual condition you care about, not a guess about how long it takes.

## When to Use

- Tests or scripts use arbitrary delays (`time.sleep()`, `setTimeout`) to wait for async work, background processes, or file creation.
- Tests pass sometimes and fail under load.

## Core Pattern

Poll a predicate on a short interval (e.g., 10–50ms) with an explicit timeout and a descriptive error message when the timeout expires:

- Wait for a file to exist or a job state to change rather than sleeping N seconds.
- Always call the state getter *inside* the loop (never cache stale state before polling).
- Always include a timeout so a broken condition fails loudly instead of hanging forever.

## When Arbitrary Timeout IS Correct

Only when testing actual time-based behavior (debounce, throttle, periodic ticks) — first wait for the triggering condition, then sleep for the documented interval and comment WHY.
