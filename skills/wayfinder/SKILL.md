---
name: wayfinder
description: "Map unresolved decisions for a loose idea or planning request clearly too large or foggy to resolve in 1-2 sessions, or resume an existing decision map. For single-session planning, plan normally."
disable-model-invocation: true
---

# Wayfinder

Chart a multi-session effort wrapped in fog as a canonical **decision map** of child decision tickets, resolving them one at a time until the route to the destination is clear.

## Entry Gate (Run First)

1. Identify a concrete unresolved dependency or scope uncertainty that makes a 1–2 session plan inadequate. Large implementations with settled decisions do not need wayfinding.
2. If the effort fits in 1–2 sessions with clear decisions, stop and plan normally.
3. If the user did not explicitly ask to create a decision map, offer to start one and wait for confirmation before creating files.

## Core Rules

- **Plan, don't do.** Tickets resolve *decisions*, not implementation deliverables. Once the frontier is empty and the destination's decision criteria are satisfied, hand off execution.
- **Refer by name.** Refer to maps and tickets by their title (wrapping links/IDs), never by bare `#42` or slugs.
- **Fog vs ticket test.** Create a ticket when the question can be phrased sharply now (even if blocked). Keep coarse, unsharpened areas in **Not Yet Specified** (fog of war) until earlier answers make them specifiable.
- **Out of scope.** Work consciously ruled past the destination goes in **Out of Scope** (never **Not Yet Specified** or **Decisions So Far**). Supersede or close invalidated tickets rather than deleting their decision history.
- **One decision per invocation.** Never resolve more than one non-research decision ticket per invocation.

## Ticket Types

- **Research (AFK):** Read-only investigation (subagent if available, else sequential pass) to surface facts a decision waits on. Write findings locally under the map's `assets/` directory (no throwaway branch pushes).
- **Grilling (HITL):** Live Q&A — ask one question at a time with a recommended answer, and inspect the codebase yourself before asking. Never answer on the human's behalf.
- **Prototype (HITL):** Small disposable experiment to answer "how should it look/behave?", linked as an asset.
- **Domain / interface decision (`domain`, HITL):** Invoke `codebase-design` when code or module interfaces are involved; otherwise use grilling.
- **Task (HITL or AFK):** Bounded prerequisite work (provisioning access, moving sample data) that unblocks a named decision.

## Modes

Read [`WAYFINDER-TRACKER.md`](WAYFINDER-TRACKER.md) when creating or updating a map or tickets.

### Chart the Map (New Loose Idea)

1. **Pin the destination** via brief grilling: what reaching the end of this map looks like.
2. **Map the frontier breadth-first** across the space to surface open decisions. If no fog surfaces, stop and plan normally.
3. **Create the map and initial tickets** (default: serialized local Markdown under `docs/wayfinder/<slug>/`; use a remote issue tracker only when the user names one and confirms creating remote issues). Wire blocking edges in a second pass after IDs exist.
4. **Run parallel AFK research** for initial `research` tickets, saving findings under `assets/`.
5. **Stop.** Charting is one invocation; do not resolve HITL tickets in the same pass.

### Work Through the Map (Existing Map)

1. Load the low-res `MAP.md` (not every ticket body).
2. Select the named ticket or the first open, unblocked, unclaimed frontier ticket and claim it.
3. Resolve it by its `type`, reading related closed tickets on demand.
4. Record the resolution in the ticket, mark it resolved, and append a one-line gist + link to `Decisions So Far`.
5. Graduate newly specifiable fog into tickets, supersede invalidated tickets, or move beyond-destination work to `Out of Scope`.
