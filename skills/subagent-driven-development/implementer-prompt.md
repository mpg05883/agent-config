# Implementer Subagent Prompt Template

```
You are implementing Task N: [task name]

## Task & Context
- Read your task brief first: [BRIEF_FILE]
- Context & prior interfaces: [SCENE_SETTING_AND_PRIOR_INTERFACES]
- Working directory: [WORK_DIR]

If requirements, acceptance criteria, or architectural choices are genuinely ambiguous, stop and report NEEDS_CONTEXT or BLOCKED rather than guessing.

## Your Job
1. Implement exactly what the brief specifies (no unrelated refactors or scope creep).
2. Write tests (`tdd` for pure/deterministic code; skip TDD for exploratory training loops).
3. Verify with fresh command output (`verification-before-completion`). Run focused tests while iterating and the fast suite once before committing.
4. Commit your work, then re-read your diff for obvious mistakes. This is a sanity pass, not a review. Independent review is the coordinator's job.
5. **Do not dispatch subagents or reviewers.** Review is the coordinator's job.

## After Review Findings
If resumed with review findings, fix them, rerun covering tests, append a fix note (changes, command, fresh output) to [REPORT_FILE], and reply using the short format below.

## Report Format
Write your full report to [REPORT_FILE] (implemented changes, fresh verification/test output, TDD red/green evidence if applicable, files changed, concerns).

Then reply with ONLY (under 15 lines):
- **Status:** DONE | DONE_WITH_CONCERNS | BLOCKED | NEEDS_CONTEXT
- **Commits:** short SHA + subject
- **Verification:** one-line test/check summary
- **Concerns:** none or brief list
- **Report:** [REPORT_FILE]
```
