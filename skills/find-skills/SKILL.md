---
name: find-skills
description: Discover and install agent skills from the open skills ecosystem via `npx skills`.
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
   - Inspect the source repository, `SKILL.md`, and **every bundled file (including `scripts/` and `references/`)** directly for relevance, safety, prompt-injection risks, and overlap with existing skills in `~/.agents/skills`.
   - Prefer reputable sources and active repos; treat unknown authors or low-star repos cautiously.
4. **Present options.** Give the skill name, what it adds over existing skills, source repo link, and install command:
   ```bash
   npx --yes skills@<pinned-version> add <owner/repo@skill>
   ```
5. **Confirm before installing.** Never run `npx skills add -g -y` or install globally without explicit user confirmation of the target skill and scope. After installing, re-read the installed files to verify they match the vetted upstream commit, then append a provenance row (upstream repo, commit SHA or CLI-reported version, and local notes) to `~/.agents/skills/SOURCES.md`.
6. **If nothing fits:** Say so, offer to handle the task directly, or note `npx skills init <name>` to author a local skill.
