---
name: code-review
description: "Two-axis (Standards + Spec) review of changes since a fixed point (commit, branch, tag, or merge-base). Runs in fresh independent read-only reviewer context(s) separate from the coding agent. Use when asked for a two-axis review, to \"review since X\", or to verify a branch/PR against both repo standards and its originating spec."
---

Two-axis review of the changes since a fixed point the user supplies:

- **Standards**: does the code conform to this repo's documented coding standards and clean design heuristics?
- **Spec**: does the code faithfully implement the originating spec, plan, or request?

**Independence rule:** The agent that wrote the code MUST NOT be the agent that reviews it. Run each review axis in a **fresh, read-only reviewer context** (subagent or separate CLI session) so implementation assumptions cannot bias the review.

## Process

### 1. Pin the fixed point

Whatever the user said is the fixed point (a commit SHA, branch name, tag, `main`, `HEAD~5`, etc.). If they didn't specify one, default to the merge-base with `main`/`master` if on a feature branch, or ask the user.

The diff is `git diff --merge-base <fixed-point>` plus any untracked files (`git ls-files --others --exclude-standard`). List the commits with `git log <fixed-point>..HEAD --oneline`.

Before going further, confirm the fixed point resolves (`git rev-parse <fixed-point>`) and the diff is non-empty. A bad ref or empty diff should fail here, not inside reviewer agents.

### 2. Identify the spec source

Look for the originating spec or task contract, in this order:

1. A path, issue, or spec the user passed directly.
2. A spec or plan file under `docs/`, `specs/`, `notes/`, or `.scratch/` matching the branch name or task.
3. Issue/PR references in commit messages (`#123`, `Closes #45`, etc.) if a tracker CLI (e.g., `gh`) is available.
4. The task prompt or agreed plan from the current conversation (include it verbatim in the reviewer brief).
5. If nothing is found, ask the user where the spec is. If they say there isn't one, skip the **Spec** reviewer and report "no spec available".

### 3. Identify the standards sources

Search the repo for files that document coding or project standards: `AGENTS.md`, `CLAUDE.md`, `CODING_STANDARDS.md`, `CONTRIBUTING.md`, `pyproject.toml` (linter/formatter rules), etc.

On top of whatever the repo documents, the Standards axis always carries the **smell baseline** below (Fowler, _Refactoring_, ch. 3). Two rules bind it:

- **The repo overrides.** A documented repo standard always wins; where it endorses something the baseline would flag, suppress the smell.
- **Always a judgement call.** Each smell is a labelled heuristic ("possible Feature Envy"), never a hard violation. Skip anything automated tooling/linters already enforce.

Each smell reads *what it is* → *how to fix*; match it against the diff:

- **Mysterious Name**: a function, variable, or type whose name doesn't reveal what it does or holds. → rename it; if no honest name comes, the design's murky.
- **Duplicated Code**: the same logic shape appears in more than one hunk or file in the change. → extract the shared shape, call it from both.
- **Feature Envy**: a method that reaches into another object's data more than its own. → move the method onto the data it envies.
- **Data Clumps**: the same few fields or params keep travelling together (a type wanting to be born). → bundle them into one type, pass that.
- **Primitive Obsession**: a primitive or string standing in for a domain concept that deserves its own type. → give the concept its own small type.
- **Repeated Switches**: the same `switch`/`if`-cascade on the same type recurs across the change. → replace with polymorphism, or one map both sites share.
- **Shotgun Surgery**: one logical change forces scattered edits across many files in the diff. → gather what changes together into one module.
- **Divergent Change**: one file or module is edited for several unrelated reasons. → split so each module changes for one reason.
- **Speculative Generality**: abstraction, parameters, or hooks added for needs the spec doesn't have. → delete it; inline back until a real need shows.
- **Message Chains**: long `a.b().c().d()` navigation the caller shouldn't depend on. → hide the walk behind one method on the first object.
- **Middle Man**: a class or function that mostly just delegates onward. → cut it, call the real target direct.
- **Refused Bequest**: a subclass or implementer that ignores or overrides most of what it inherits. → drop the inheritance, use composition.

### 4. Run both reviewers in fresh independent contexts (Platform-Agnostic)

- **If your platform supports subagents** (e.g., Antigravity, Claude Code, Codex): launch two fresh, read-only subagents in parallel (one for **Standards**, one for **Spec**). On Claude Code, use `Explore` or `Plan` (no Edit/Write) rather than `general-purpose`. On Antigravity, use the read-only `research` subagent. Do not pass your implementation reasoning — only pass the diff commands, commit list, verification evidence (if any), and the axis-specific brief below.
- **If your platform does not support read-only subagents** (e.g., Grok Build or Gemini CLI without a generic Task/subagent tool, or when you want cross-model independence): invoke another installed read-only coding CLI — e.g. `claude -p --permission-mode plan --allowedTools "Read,Grep,Glob,Bash(git diff:*),Bash(git log:*)"`, `codex exec -s read-only`, or `agy -p --mode plan` (confirm exact flags with `<cli> --help` if a CLI has updated) — or tell the user to run the review in a fresh agent session. Never silently fall back to self-reviewing code you just wrote in the same context.

**Standards reviewer prompt** should include:

- Both diff commands and the commit list.
- The list of standards-source files found in step 3, **plus the smell baseline from step 3** pasted in full.
- The brief: "Report, per file/hunk where relevant, (a) every place the diff violates a documented standard: cite the standard (file + rule); and (b) any baseline smell you spot: name it and quote the hunk. Distinguish hard violations from judgement calls: documented-standard breaches can be hard, but baseline smells are always judgement calls, and a documented repo standard overrides the baseline. Skip anything tooling enforces. Under 400 words."

**Spec reviewer prompt** should include:

- Both diff commands, the commit list, and any fresh verification output.
- The path or pasted contents of the spec / contract.
- The brief: "Report: (a) requirements the spec asked for that are missing or partial; (b) behaviour in the diff that wasn't asked for (scope creep); (c) requirements that look implemented but where the implementation looks wrong or unverified. Quote the spec line for each finding. Under 400 words."

If the spec is missing, skip the Spec reviewer and note this in the final report.

### 5. Aggregate

Present the two reports under `## Standards` and `## Spec` headings, verbatim or lightly cleaned. Do **not** merge or rerank findings, because the two axes are deliberately separate (see _Why two axes_).

End with a one-line summary: total findings per axis, and the worst issue _within each axis_ (if any). Don't pick a single winner across axes: that's the reranking the separation exists to prevent.

## Why two axes

A change can pass one axis and fail the other:

- Code that follows every standard but implements the wrong thing → **Standards pass, Spec fail.**
- Code that does exactly what the spec asked but breaks the project's conventions → **Spec pass, Standards fail.**

Reporting them separately stops one axis from masking the other.
