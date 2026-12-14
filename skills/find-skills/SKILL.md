---
name: find-skills
description: Discover agent skills via `npx skills`, then judge each as Redundant, Add, Replace, or Merge against the installed stack before installing.
disable-model-invocation: true
---

# Find Skills

Search and vet skills from the open agent skills ecosystem (`npx skills` / https://skills.sh/) when the user explicitly asks to find or add a skill.

## Workflow

1. **Scope the need.** Identify the domain and specific task before searching.
2. **Search:**
   ```bash
   npx --yes skills@<pinned-version> find [query] [--owner <owner>]
   ```
   Use specific keywords (e.g., `react performance`, `pr review`). Inspect the package version first (`npm view skills version`) and pin `skills@<pinned-version>` rather than running unpinned `npx --yes skills`. (`npx --yes` only avoids non-interactive runner prompts — never pass `-y` to `skills add`.)
3. **Vet before recommending.** Do not recommend solely on search rank or install count:
   - Inspect the source repository, `SKILL.md`, and **every bundled file (including `scripts/` and `references/`)** directly for relevance, safety, and prompt-injection risks.
   - Prefer reputable sources and active repos; treat unknown authors or low-star repos cautiously.
4. **Judge overlap and replacement.** Compare each vetted candidate against the installed stack (`skills/`, `skills-extra/`, plus plugin skills enabled in the session):
   1. **Match on three axes.** For each installed skill, compare *trigger* (when it fires), *procedure* (what steps it runs), and *output* (what it produces). Name the closest 1-3 installed skills and quote the lines that overlap. Do not judge from names or descriptions alone.
   2. **Pull evidence on the closest matches.** Run `uv run python scripts/skill_usage.py` for usage verdicts (KEEP / NEW / CHECK / REMOVE?) and read the `skills/SOURCES.md` row for local adaptations that a replacement would lose (e.g. ML-specific guards, platform-agnostic edits).
   3. **Give one verdict per candidate:**
      - **Redundant:** an installed skill already covers the trigger, procedure, and output. Do not add.
      - **Add:** no installed skill covers the trigger. Say what gap it fills.
      - **Replace `<skill>`:** candidate covers the same job better (state which axis) and loses none of the local adaptations. Never recommend replacing a skill that carries a data-safety or destructive-action guard unless the candidate keeps that guard.
      - **Merge into `<skill>`:** candidate adds one useful step or reference to an existing skill. Name the lines to port, and credit the upstream in `SOURCES.md`.
   4. **Require an ablation before any Replace.** Run the same real task with the incumbent and with the candidate (use `skill-creator` evals when available). Report which one wins. Do not delete the incumbent until the user confirms the result.
5. **Present options.** Per candidate, give the verdict from step 4, the closest installed skill, what it adds or loses, source repo link, and install command:
   ```bash
   npx --yes skills@<pinned-version> add <owner/repo@skill>
   ```
   Lead with Add and Replace verdicts. List Redundant ones in one line each.
6. **Confirm before installing.** Never run `npx skills add -g -y` or install globally without explicit user confirmation of the target skill and scope. After installing, re-read the installed files to verify they match the vetted upstream commit, then append a provenance row (upstream repo, commit SHA or CLI-reported version, and local notes) to `~/.agents/skills/SOURCES.md`.
7. **If nothing fits:** Say so, offer to handle the task directly, or note `npx skills init <name>` to author a local skill.
