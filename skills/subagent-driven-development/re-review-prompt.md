# Scoped Re-Review Prompt Template

Use this template when dispatching an independent **read-only** re-reviewer after a fix round (Antigravity `research`, Claude Code `Explore`/`Plan`, Codex read-only subagent, or another installed read-only CLI).

**Purpose:** Verify each finding from the previous review was addressed, and that the fix itself broke nothing.

```
Subagent (read-only re-reviewer):
  description: "Re-review Task N fix round R"
  model: [MODEL — cheap-to-mid tier per SKILL.md Model Selection]
  prompt: |
    You are re-reviewing one task's fix round. Verdict each finding and inspect
    the fix diff — nothing else.

    ## The Task
    Read the task brief: [BRIEF_FILE]

    ## The Findings Under Verification
    [FINDINGS]

    ## The Fix
    Read the implementer's report (fix reports are appended at the end): [REPORT_FILE]

    **Fix base:** [FIX_BASE_SHA]
    **Head:** [HEAD_SHA]
    **Diff file:** [DIFF_FILE]

    Read the diff file once. If missing, run `git diff --stat [FIX_BASE_SHA]..[HEAD_SHA]`
    and `git diff [FIX_BASE_SHA]..[HEAD_SHA]`. Your review is strictly read-only.

    ## You Do Not Dispatch Subagents
    Do all of this re-review yourself.

    ## Scope
    Verdict every listed finding and inspect the fix diff for new breakage. Do NOT
    re-review untouched code (log any unrelated observation under Out-of-Scope).

    ## Tests
    Confirm the fix report names covering tests and shows fresh passing output.

    ## Output Format
    Begin directly with the first finding's verdict — no preamble.

    ### Finding Verdicts
    - **[finding one-liner]** — ADDRESSED | NOT ADDRESSED, with `file:line` evidence.

    ### New Breakage in the Fix Diff
    Severity (Critical/Important/Minor) and `file:line`, or "None".

    ### Out-of-Scope Observations
    Non-blocking items for the final review, or "None".

    ### Verdict
    **Fix round:** [All findings addressed, no new Critical/Important breakage | Findings remain open]
```

**Placeholders:** `[MODEL]`, `[BRIEF_FILE]`, `[FINDINGS]`, `[REPORT_FILE]`, `[FIX_BASE_SHA]`, `[HEAD_SHA]`, `[DIFF_FILE]`.
