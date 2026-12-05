---
name: verification-before-completion
description: Use when about to claim work is complete, fixed, or passing, before committing or creating PRs - requires running fresh verification commands against the current code state and confirming output first.
---

# Verification Before Completion

**Iron Law:** NO COMPLETION CLAIMS WITHOUT FRESH VERIFICATION EVIDENCE.

Never use "should pass", "probably fixed", or "looks good" in place of running the verification command against the **current code state**.

## The Gate Function

Before claiming any task is complete, fixed, or passing (or committing / opening a PR):

1. **IDENTIFY:** Which exact command proves this claim?
2. **RUN:** Execute the full command fresh against the current tree.
3. **READ:** Inspect the full output, exit code, and failure count.
4. **VERIFY:** Confirm the output directly supports the claim (if not, report actual status with evidence).
5. **CLAIM:** State the result alongside the command and observed output.

## Claim → Required Evidence

| Claim | Requires | Not Sufficient |
|-------|----------|----------------|
| Tests pass | Fresh test run: exit 0, 0 failures | Prior run before edits, "should pass" |
| Linter clean | Linter output: 0 errors | Partial check, extrapolation |
| Build succeeds | Build command: exit 0 | Linter passing, logs look fine |
| Bug fixed | Original symptom / repro now passes | Code edited without re-running repro |
| Regression test works | Red-green verified (fails without fix, passes with fix) | Test passes once |
| Subagent completed | VCS diff + fresh check confirm changes | Trusting subagent's "success" message |
| Requirements met | Line-by-line check against spec/plan | Tests passing alone |

## Scope

- Applies to every completion/pass/fix claim, commit, and PR — including paraphrases or implications of success.
- If a check could only be run partially (e.g., CPU smoke test instead of full GPU run), state the exact scope run and any unverified gap honestly.
