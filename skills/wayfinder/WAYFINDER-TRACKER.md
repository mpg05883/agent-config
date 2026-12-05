# Wayfinder Tracker Contract

Default to **serialized local Markdown** (one active session per map) unless the user names a remote tracker (e.g., GitHub Issues, Linear) and confirms creating remote issues.

## Local Markdown Layout

```text
docs/wayfinder/<effort-slug>/
  MAP.md
  tickets/
    D001-<short-slug>.md
  assets/
    research-<topic>.md
```

## `MAP.md` Template

Because local Markdown has no live issue-query UI, keep a compact **Open Tickets** index inside `MAP.md` alongside closed decisions.

```markdown
# <Effort Title>

## Destination
<1–2 lines: the spec, decision, or change this map is finding its way to.>

## Notes
<Domain context, standing preferences, relevant skills.>

## Open Tickets
| Ticket | Type | Status | Blocked By |
| :--- | :--- | :--- | :--- |
| [D001: <Title>](tickets/D001-slug.md) | grilling | open | — |

## Decisions So Far
- [D000: <Closed Title>](tickets/D000-slug.md): <one-line gist of the answer>

## Not Yet Specified
- <In-scope fog too coarse to ticket yet>

## Out of Scope
- <Work ruled past the destination + why>
```

## Ticket Template (`tickets/D001-<slug>.md`)

```markdown
---
id: D001
title: "<Decision title>"
type: grilling # research | prototype | grilling | domain | task
status: open   # open | claimed | resolved | superseded | out_of_scope
blocked_by: [] # e.g. [D000]
claimed_by: ""
claimed_at: ""
---

## Question
<One answerable decision and the acceptance evidence needed to close it.>

## Resolution
*(Recorded on close: the decision, evidence/asset links, and any remaining uncertainty.)*
```

## Concurrency and Remote Trackers

- **Local Markdown:** File edits are not atomic locks — serialize work to one session per map unless isolating on separate branches.
- **Remote trackers:** Use native parent/child and blocking relationships when available. Note that human assignee is not an atomic lock when multiple sessions run for the same user; coordinate explicitly. Never delete invalidated tickets — close and link them as superseded or out of scope.
