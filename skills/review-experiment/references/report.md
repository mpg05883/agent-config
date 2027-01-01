# Review report contract

Return one Markdown report. Use exactly the six level-two headings below in order. Only section 2 has level-three headings. Replace every placeholder, retain the four tiers in order and omit instructions. Include no extra summary block, JSON, YAML or footer. Use precise file paths, revisions, run IDs, record keys, cells or timestamps. Redact secrets.

## Decision rules

- **Critical** means unsafe execution, invalid primary evidence or a fatal design flaw. Always BLOCKED.
- **High** means a material threat to validity, reproducibility or the intended decision. BLOCKED unless a human explicitly waived that specific finding for this scope. Retain the finding and cite who waived it, where and for which decision. For a waived High retain its complete original bullet including continuation lines verbatim with the same ID and scope, recording updates and waiver details in section 5. No automatic waivers. A waiver cannot make a false claim true.
- **Medium** means a bounded limitation or consequential reporting gap. **Low** means minor polish without scientific impact.
- The audit copy leaves out raw data, checkpoints, credentials and live execution by design. That alone is never a High or a reason to block: record it in section 5 and use CAVEATS. Evidence the project should have exported but did not, such as a missing run, table or validation log, still counts.
- Plan changes listed in a target's amendments.json are approved. Do not report them as drift.
- Use BLOCKED for any Critical, unwaived High or missing evidence essential to the requested decision. Use CAVEATS for remaining substantive limitations, including waived Highs. Use READY only when the requested stage is supported with at most minor nits. For multiple targets, use the most restrictive applicable decision. Pre-run readiness covers launch only.
- In each tier use either the standalone word `None` or one top-level bullet per finding. Start each bullet literally with `- [Critical 1] `, `- [High 1] `, `- [Medium 1] ` or `- [Low 1] ` as appropriate. Write IDs in this full form everywhere, never abbreviated. Number uniquely within each tier starting at 1. Include every Critical, High and Medium finding. List at most 3 Low findings, only ones that could change what a reader concludes, and drop the rest. Give Medium and Low findings at most three sentences before the recommendation. Cross-reference IDs elsewhere instead of duplicating findings. For rechecks, a retained finding keeps its old number even if that leaves gaps, new findings take unused numbers, and old IDs are mapped explicitly.
- End every finding's bullet with an indented `Recommendation:` line, never a new bullet, giving one of:
  - `Fix.` State the smallest corrective action, whether it needs reanalysis or a rerun, and the acceptance check.
  - `OK to ignore.` Medium and Low only. State why the decision and claims still hold, and what would change that.
  - `Acceptable with waiver.` High only, in place of `OK to ignore`. State the risk the human would accept and the claims it limits. The High stays blocking until waived.
  Critical findings are always `Fix.` Recommend for the requested decision, not for general polish. A recommendation never changes severity or verdict. A waived High stays verbatim, so record any changed recommendation in section 5.
- End with exactly one standalone line chosen from `Verdict: READY`, `Verdict: CAVEATS` or `Verdict: BLOCKED`. Do not wrap it in markup. The example ending below assumes an unresolved Critical.

## Template

```markdown
## 1. Executive verdict

[Give one table row per experiment with branch, scientific validity, implementation correctness, reproducibility level, readiness and most important issue. Identify the decision, stage, reviewed revisions, assumptions and strongest supported conclusion.]

## 2. Findings by severity

### Critical

- [Critical 1] [Specific issue and affected targets.] [Expected versus observed, primary source and independent confirmation.] [Impact on decisions or results.]
  Recommendation: Fix. [Smallest corrective action, reanalysis or rerun, and acceptance check.]

### High

None

### Medium

None

### Low

None

## 3. Experiment plan coverage

[Identify the plan revision, approval evidence and amendments. Assess whether the design answers the question independently of implementation fidelity.]

| Requirement | Expected | Observed evidence | Status and consequence |
| --- | --- | --- | --- |
| [One per commitment] | [Criterion] | [Locator] | [Complete, Partial, Missing, Incorrect or Unverifiable, with approved or unexplained deviation and finding ID if relevant] |

## 4. Cross-experiment findings

[State which comparisons hold, which fail and why. Identify shared dependencies, affected claims and finding IDs. If inapplicable, state why.]

## 5. Verification performed

[Give reproducible commands or checks, observed outputs, independent confirmations, reconstruction coverage and tolerances. Separate executed, sampled, skipped and blocked checks. State what remains unknown and how that limits the verdict. For rechecks, map each prior finding to current evidence and status.]

## 6. Recommended next steps

- **Launch** [Proceed, hold or inapplicable, with reason.]
- **Trust** [Name the results usable now and those requiring recomputation or rerun.]
- **Interpretation** [State defensible claims and limits.]
- **Publication** [Identify what can be shared and what must change first.]

[Order corrective actions by dependency and impact. Include acceptance checks, distinguish reanalysis from reruns and name the first action. Never imply authorization to execute.]

Verdict: BLOCKED
```
