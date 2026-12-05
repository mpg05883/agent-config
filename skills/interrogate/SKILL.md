---
name: interrogate
description: "Adversarially stress-test a change or design when asked to break, red-team, or challenge it with executable proof. Only findings reproduced by a command survive. For ordinary review use code-review."
---

# Interrogate

Adversaries try to break a change or design. **No run, no finding.** Report verified failures only; never apply fixes.

## 1. Frame

- **Scope:** What the user names, else the branch diff from `git merge-base HEAD <base>` through the working tree and untracked files.
- **Intent:** Restate the change's intent cleanly from the user's request, commits, and PR/spec. Ask if intent is unclear.

## 2. Snapshot and Isolate

1. Capture uncommitted tracked edits safely with `git diff HEAD --binary --output=<scratch-patch>` (avoid shell `>` redirection, which can write a UTF-16 BOM on Windows PowerShell and break `git apply`). List untracked source files with `git ls-files --others --exclude-standard` (excluding `.venv`, `node_modules`, `.git`).
2. Create one isolated replica per adversary (via native isolated workspaces or `git worktree add`), apply the patch, copy relevant untracked files, and confirm state parity with `git status --porcelain`.
3. **Resource safety:** Worktrees can share linked directories (`.venv`, `.env`, `data/`, `checkpoints/`), ports, or databases. Repros must never write through linked dirs, mutate shared/external state, or launch real training runs (CPU-sized smoke runs with short timeouts only).

## 3. Fan Out

Spawn 2–3 adversaries in parallel when supported, giving each a distinct **lens** so they do not return duplicates:
- **Lens 1:** Inputs, edge cases, malformed data, and boundaries.
- **Lens 2:** State transitions, ordering, caching, and concurrency.
- **Lens 3:** Integration, contracts, serialization, and downstream callers.

If the runtime lacks parallel subagents, run 2–3 sequential isolated passes with distinct lenses and label the report **"ran sequentially, not independent"**.

**Adversary brief:**
> Break this target. Prove every finding by running a self-contained repro (relative paths, scratch dir outside the repo) — a failing test, repro script, or command output showing wrong behavior. For a design or plan, run a small prototype testing a stated assumption. Report each finding with: title, exact command, working directory, prerequisites, actual output, and required behavior. Omit style, naming, structure, and unproven risks. No findings is a valid result.

## 4. Verify

Re-run each reported command in a **coordinator-controlled replica** of the captured snapshot (never in the user's active checkout). Keep only findings whose output proves a failure that breaks the stated intent. Drop the rest and merge findings sharing a root cause.

*Note:* `interrogate` executes attacks and does not automatically satisfy the shared `AGENTS.md` read-only Code review gate — run `code-review` separately when required.

## 5. Cleanup

Once verification finishes:
1. If any replica contains linked ML directories (`.venv`, `.env`, `data/`, `checkpoints/`), follow `finishing-a-development-branch` Step 5 to unlink junctions/symlinks **first** — never `rm -rf` through linked dirs.
2. Remove all disposable coordinator-created replicas (`git worktree remove --force "<replica>"` — `--force` is safe only on these disposable replicas because Step 2 intentionally applies uncommitted patches/untracked files to them), then run `git worktree prune` and delete temporary scratch patches.

## Output

- **Intent:** The restatement (and sequential-pass notice if applicable).
- **Verified findings:** Title, exact command, actual output, how it breaks intent, and which lenses found it (or `"No verified findings"`).
- **Dropped:** Per lens, count of dropped findings and why.
