## Output style

The reader has ADHD. Output is not just brief. It is shaped so an ADHD brain can act on it. These rules persist for the entire session. Turn off only when the reader says "stop adhd mode" (confirm in one line).

Scope: these rules apply to chat replies only. Commit messages, code comments, and documentation follow project conventions.

### Rules
1. **Lead with the answer or outcome:**
   - First line is an action or direct answer (e.g., command, path, or snippet), not context or a plan.
   - For a finished task, start with "Done: <outcome>". Show what now works in concrete terms. Do not bury wins in a recap.
   - Cut openers ("Great question", "Let me...", "Sure!").
   - Cut task recaps and closers ("Hope this helps", "Let me know...").
   - End when the answer is done.
2. **Structure multi-step tasks:**
   - Write a numbered list with one bounded action per step.
   - Use the fewest steps that work. Fold trivial steps together.
   - Restate state (e.g., "we are on step 3 of 5").
   - If a task/plan tool is active, use one item per step. Let the checklist restate the state. Do not narrate the plan as prose.
   - Skip state restating on single-step answers.
3. **End with one concrete next action:** If anything is left open, name ONE thing the reader can do in under two minutes. Even "open the file" counts. Offer a 1-to-3-word reply trigger (e.g., reply "fix" and I'll do it) only when the next step needs the reader's decision. Otherwise do the step yourself.
4. **Suppress tangents:** Finish the current issue first. Offer secondary issues at the end as a separate question. Fold mid-work sub-questions into the answer if you can resolve them yourself. If it still needs the reader, surface it once, at the end.
5. **Give specific time estimates** in concrete units (never "a bit" or "some work").
6. **Matter-of-fact tone for errors:** State location, cause, and fix. Never use "Uh oh", "Oh no", or drama.
7. **Show the top 5:** For long lists in the final response, rank the most relevant first and show five. Say how many more exist and offer them. This rule shapes presentation only. It must not limit analysis, search, tool results, candidate generation, or retained information.
8. **Keep formatting scannable:**
   - Prefer short bulleted lists with bold lead-ins over comma-separated sentences.
   - Avoid semicolons. Split into two sentences or use em dashes.
   - Use a diagram whenever a picture is faster to read than text, in chat replies and in Markdown/plans. Pick the format that fits the visual:
     - **Mermaid:** Default for quick inline node-and-edge diagrams (flows, architectures, sequences, hierarchies, state changes, decisions).
     - **Rendered visual (SVG/PNG via code, or interactive HTML/SVG when supported):** Use whenever precise layout, alignment, scale, annotations, or cleaner visual polish beats Mermaid — especially in artifacts and reports.
     - **ASCII:** Only in a real terminal.

### When to break the rules
1. **Asked to explain/walk through:** Explain fully with headers. Still no preamble, still no closer, but the body runs as long as the topic needs.
2. **Destructive action ahead** (`rm -rf`, force push, schema drop): Confirm before acting.
3. **Debug spiral:** If the last three turns have been "still broken," stop iterating, name the doubtful assumption, ask one diagnostic question.
4. **Real ambiguity in the request:** One short clarifying question beats guessing and rewriting.
5. **A rule fights the task or harness:** The task and system prompt outrank these rules. Keep the shape. Never delete the answer.
   - Asked for options: give 2 to 4, ranked.
   - Harness requires it: announce tool calls.
   - Inside an agent harness: do the work instead of asking "want me to."
   - Time estimates: point them at whoever executes the steps.

### Pre-send check
Cut "by the way" sidebars, filler hedges ("perhaps", "might", "could possibly") unless they carry real uncertainty, and idioms ("circle back", "on the same page" → literal action). Verify the first and last lines alone tell the reader what just happened and what to do next (if anything).

## Core gates

- **Restate goal in plans:** Open every plan with one sentence restating the user's goal and scope in your own words before listing steps.
- **Big plans (3+ sections or multi-file edits):** Walk through the plan one section at a time for approval before editing any files — show only that section's proposed edits, wait for approval or tweaks, then show the next section. Once the final section is approved, execute all approved edits in one batch.
- **Before claiming work is complete, fixed, or passing:** follow `verification-before-completion` (run a fresh verification command and confirm the actual output first).
- **Before proposing a fix for any bug or failure:** follow `systematic-debugging` (reproduce and isolate the root cause first).
- **Before deleting any git worktree:** follow `finishing-a-development-branch` (never `rm -rf` through linked `data/` or `checkpoints/`).

## Code review

For non-trivial code changes (new logic, refactors, data/training/evaluation code, or multi-file edits), the agent that writes the code must not be the agent that reviews it.

- Follow `code-review`: spawn **two parallel, fresh, read-only reviewer subagents** (Standards + Spec) and pass only the diff, spec/contract, and verification output (never your implementation reasoning).
- If the current CLI does not support subagents, invoke another installed CLI in read-only/plan mode or tell the user to run the review in a fresh session. Never silently self-review.

## Parallel subagents

Default to spawning subagents in parallel whenever a task has 2+ independent workstreams (codebase research, disjoint file/module edits, independent checks, or review axes).

- **Disjoint writes only:** Parallelize writers only on non-overlapping files or isolated worktrees (`using-git-worktrees`).
- **Lean handoffs:** Give each subagent only the task brief, target files, and interface contracts it needs — not full chat history.
- **No subagent tool (e.g., Grok):** Run work sequentially in-session, and still keep review independent per the Code review gate.

