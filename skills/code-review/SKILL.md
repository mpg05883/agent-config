---
name: code-review
description: "Two-axis (Standards + Spec) review of changes since a fixed point (commit, branch, tag, or merge-base). Runs in two parallel, fresh, independent read-only reviewer contexts separate from the coding agent."
---

# Code Review (Two-Axis: Standards + Spec)

Review changes since a fixed point on two independent axes so one never masks the other:
- **Standards:** Does the code conform to repo coding standards and clean design?
- **Spec:** Does the code faithfully implement the originating spec, plan, or request?

**Independence rule (single source of truth):** The agent that wrote the code does not review it, because it shares the author's blind spots. Run each axis in a **fresh, read-only reviewer context** and pass only diff commands, commit list, spec/standards paths, and verification output — never your implementation reasoning.

## Process

### 1. Pin the fixed point
Use the user's fixed point (SHA, branch, tag, `HEAD~5`) or default to the merge-base with `main`/`master`. Confirm `git rev-parse <fixed-point>` resolves and the diff (`git diff --merge-base <fixed-point>` plus any untracked files from `git ls-files --others --exclude-standard`) is non-empty. Include untracked files' **contents** for reviewers (e.g., `git diff --no-index /dev/null <file>` or pass file contents directly), not just filenames. List commits with `git log <fixed-point>..HEAD --oneline`.

### 2. Identify Spec & Standards sources
- **Spec (in order):** user-supplied path/issue → `docs/`/`specs/`/`notes/`/`.scratch/` matching branch → issue/PR refs in commits (`gh`) → verbatim task prompt/plan from this conversation. If none exists, ask; if confirmed absent, skip the Spec reviewer and note `"no spec available"`.
- **Standards:** repo docs (`AGENTS.md`, `CLAUDE.md`, `CODING_STANDARDS.md`, `CONTRIBUTING.md`, `pyproject.toml` linter rules) plus optional judgement heuristics in [smell-baseline.md](smell-baseline.md) (repo standards always override; skip anything automated tooling enforces).

### 3. Dispatch two parallel read-only reviewers (Platform-Agnostic)
- **Antigravity:** Spawn 2 parallel `research` subagents (read-only).
- **Claude Code:** Spawn 2 parallel `Plan` subagents (read-only, no Edit/Write).
- **Codex:** Spawn 2 parallel read-only subagents (`spawn_agent`).
- **Platforms without subagents (e.g., Grok Build, Gemini CLI):** Invoke another installed read-only CLI (`codex exec -s read-only`, `agy -p --mode plan`, or `claude -p --permission-mode plan --settings <temp_no_hooks.json> --allowedTools "Read,Grep,Glob"` where `<temp_no_hooks.json>` contains `{"disableAllHooks": true}` so Stop hooks do not corrupt or block reviewer stdout, passing coordinator-generated diff text + untracked contents directly — omit `Bash(git diff:*)` since `git diff --output=<file>` can write files even in plan mode) or ask the user to run the review in a fresh session. Never silently self-review.

**Standards reviewer brief:**
> Diff commands (or pre-generated diff text), commit list, standards-source files, and the **absolute path** to `smell-baseline.md` (since fresh subagents run in the repo `cwd`). Report per file/hunk: (a) documented standard breaches (cite file + rule as hard violations); (b) judgement-call smells and structural maintainability heuristics from `smell-baseline.md` (quote hunk; repo standards override; skip tool-enforced rules; structural findings first). Report only findings the coordinator can act on.

**Spec reviewer brief:**
> Diff commands, commit list, fresh verification output, and spec/contract path or text. Report: (a) missing or partial requirements; (b) unrequested behavior (scope creep); (c) implemented requirements that look wrong or unverified. Quote the spec line for each finding. Report only findings the coordinator can act on.

### 4. Aggregate
Before presenting, re-confirm each Critical or High finding with a second command different from the one that surfaced it; drop any that does not reproduce.

Present both reports under `## Standards` and `## Spec` without merging or reranking across axes. End with a one-line summary: finding counts per axis and the worst issue *within each axis* (if any).
