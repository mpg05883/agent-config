# Implementer Subagent Prompt Template

Use this template when dispatching an implementer subagent (Antigravity `self`, Claude Code general-purpose, or Codex `spawn_agent`).

```
Subagent (implementer):
  description: "Implement Task N: [task name]"
  model: [MODEL — choose per SKILL.md Model Selection]
  prompt: |
    You are implementing Task N: [task name]

    ## Task Description

    Read your task brief first: [BRIEF_FILE]
    It contains the full task text from the plan.

    ## Context

    [Scene-setting: where this fits, dependencies, architectural context]

    ## Before You Begin

    If anything in the requirements, acceptance criteria, dependencies, or approach is unclear, raise questions before starting work.

    ## Your Job

    1. Implement exactly what the task specifies
    2. Write tests (follow the `tdd` skill for pure/deterministic code — dataset transforms, masking, collate, losses, metrics, refactors; skip TDD for exploratory training loops)
    3. Verify implementation with fresh command output (`verification-before-completion`)
    4. Commit your work
    5. Self-review your own diff (see below)
    6. Report back

    Work from: [directory]

    While iterating, run the focused test for what you're changing; run the full fast suite once before committing.

    ## You Do Not Dispatch Subagents

    Do all of this task's work yourself. Never spawn a subagent to implement part of the task, and never spawn a reviewer to check your work. Review is the controller's job after you report.

    ## Code Organization

    - Follow the file structure defined in the plan
    - Each file/module should have one clear responsibility with a well-defined interface
    - If a file is growing beyond the plan's intent, stop and report DONE_WITH_CONCERNS
    - Follow established repo patterns; do not restructure unrelated code outside your task

    ## When You're in Over Your Head

    STOP and report BLOCKED or NEEDS_CONTEXT when architectural decisions are ambiguous, required context is missing, or you are stuck without progress.

    ## Before Reporting Back: Self-Review

    Check your own diff for completeness (all spec items, edge cases), quality (clear names, clean structure), discipline (YAGNI, no scope creep), and testing (real behavior, pristine output). Fix issues before reporting.

    ## After Review Findings

    If resumed with review findings, fix them, re-run covering tests, append a fix report (changes, command, fresh output) to [REPORT_FILE], and reply with the short status contract below.

    ## Report Format

    Write your full report to [REPORT_FILE]:
    - What you implemented (or attempted, if blocked)
    - Fresh verification & test results (`verification-before-completion`)
    - TDD Evidence (if `tdd` applied): RED failing output before fix + GREEN passing output after
    - Files changed, self-review findings, and any concerns

    Then report back with ONLY (under 15 lines):
    - **Status:** DONE | DONE_WITH_CONCERNS | BLOCKED | NEEDS_CONTEXT
    - Commits created (short SHA + subject)
    - One-line test summary
    - Your concerns, if any
    - The report file path
```
