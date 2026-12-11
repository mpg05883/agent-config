---
name: harness-prune
description: Audit your own agent setup (rules files, skills, subagents, hooks, MCP servers, plugins) for dead weight that newer models no longer need. Read-only report.
disable-model-invocation: true
---

# Harness Prune

Every piece of the **AI layer** (always-loaded rules, skills, subagents, hooks, MCP servers, plugins) was added to fix something. Models improve, so some of those fixes become **scaffolding**: they now teach the model nothing it doesn't already do. Scaffolding still costs context on every turn. This skill finds it.

The audit finds **candidates** only. Proof comes from an **ablation**: the same real task, run with and without the piece. Delete nothing during the audit.

This is a different job from `harness-audit`. That skill scores a code repo's readiness for agents. This one prunes the agent's own setup.

## Step 1 — Inventory

Scope is the global layer plus the current project's layer, unless the user names one. List every component with its path and its **always-on cost** (characters ÷ 4 ≈ tokens of text that is in context on every turn):

| Kind | Where to look | Always-on cost |
| --- | --- | --- |
| Rules | `~/.claude/CLAUDE.md`, `~/.agents/AGENTS.md`, project `AGENTS.md`/`CLAUDE.md`, `.claude/rules/` | whole file |
| Skills | `~/.claude/skills/`, `~/.agents/skills/`, project `.claude/skills/`, enabled plugins | `description` only (0 if `disable-model-invocation: true`) |
| Subagents | `~/.claude/agents/`, project `.claude/agents/` | `description` only |
| Hooks | `hooks` in `~/.claude/settings.json` and project `.claude/settings*.json` | anything the hook prints into context |
| MCP servers, plugins | `~/.claude.json`, project `.mcp.json`, `enabledPlugins` in settings | tool and skill lists they add |

Resolve symlinks and junctions first, so a file linked into two places is counted once. Done when every component has a path and a cost.

## Step 2 — Gather evidence per component

For each component, collect three facts:

1. **Origin**: why it was added. Read `git log --follow -n 5 -- <path>` and the commit messages. If there is no history, mark the origin unknown.
2. **Usage**: how often it fired in recent sessions. Count from transcripts:
   - Model-invoked skills: `grep -rhoE '"name":"Skill","input":\{"skill":"[^"]+"' ~/.claude/projects --include=*.jsonl | sort | uniq -c | sort -rn`
   - Typed slash commands: `grep -rhoE '<command-name>/[^<]+</command-name>' ~/.claude/projects --include=*.jsonl | sort | uniq -c | sort -rn`
   - Subagents: `grep -rhoE '"subagent_type":"[^"]+"' ~/.claude/projects --include=*.jsonl | sort | uniq -c`
   - Hooks: check that every command path a hook runs still exists.
   Note the date range of the transcripts you counted.
3. **Content claims**: for rules files, split the file into individual rules. Judge each rule on its own, not the file as a whole.

Done when every component, and every rule inside a rules file, has an origin, a usage count (or "n/a"), and a one-line statement of what it changes versus the model's default behavior.

## Step 3 — Bucket every item

Ask one question of each item: **what does this tell the model that it could not get from its own defaults or by reading the environment?** Then place it in exactly one bucket:

1. **Default now**: it restates behavior the current model already shows unprompted, or it works around a limitation the model no longer has (e.g. "read the file before editing", "think step by step"). → Ablation candidate.
2. **Retune**: right idea, stale value. Examples: a pinned retired model id, an old threshold or timeout, a path or tool name that changed, a skill that fired 0 times in the transcript window.
3. **Measure**: you can't tell whether the model needs it. Name the task that would test it.
4. **Protected**: facts the model can't know (the user's preferences, project conventions, private paths, data-safety gates) and every security, permission, or destructive-action guard. Protected items stay. They are never removal candidates, however rarely they fire.

Also flag across buckets:

- **Duplicates**: the same meaning stated in two places. Name the single place to keep it.
- **Caches**: text that restates a config file or `--help` output that the model can read directly.

Done when every item sits in exactly one bucket with a one-line reason.

## Step 4 — Report

Save the report as `notes/harness-prune/<YYYY-MM-DD>.md` in the audited repo (for the global layer, use `~/.agents/notes/harness-prune/`). If an earlier report exists, mark each finding **repeat** or **new**. Repeat findings are the ones worth acting on first.

```markdown
# Harness Prune — <scope> — <date>

Always-on cost: <N> tokens across <M> components (<verdict: small / normal / large>)
Transcript window: <first date> to <last date>, <K> sessions

## Default now (ablation candidates)
| Item | Path | Tokens | Reason | Ablation task | Repeat? |

## Retune
| Item | Path | What's stale | Proposed value |

## Measure
| Item | Path | Open question | Test task |

## Protected (kept)
<one line per item: item: why it stays>

## Duplicates and caches
<item: kept at X, remove from Y>

## Next step
<the single ablation with the most tokens saved per minute of testing>
```

## Step 5 — Act only on the user's pick

Stop after the report. Remove or change a component only when the user names it, and only after it passes an ablation:

1. Pick a real task the component is meant to affect.
2. Run the task with the component, then again in a fresh session with it disabled. For a skill, add `disable-model-invocation: true`. For a rule, comment it out. For a hook, remove its entry from settings for that run.
3. Compare the two results. Keep the removal only if the result without the component is as good.

Prefer disabling over deleting, so a regression is a one-line revert.

Before a repeat audit of the same layer, check `git log -n 10 --oneline` on it. This is a polish pass, so the 3-pass cap in `AGENTS.md` applies.
