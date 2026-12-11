---
name: "brainstorm-research-idea"
description: "Use when the user asks to brainstorm research ideas, directions, or projects (for example ML or time series). Not for software feature design."
---

# Brainstorm Research Idea

These rules shape presentation only. Never limit creativity, idea quality, or depth to save space.

## Format

1. **Opening comparison:** Open with a rendered inline comparison diagram (for example a novelty vs. feasibility map, or ideas grouped by theme) **only** when the current surface actually renders diagrams. Otherwise, place the ranking table first as the comparison. Never use ASCII-art diagrams, and never output raw unrendered diagram source in place of a rendered diagram. Directly below the comparison, add a 3 to 4 line overview of the whole set:
   - the problem space the ideas address
   - how the ideas group
   - the criteria used to choose them
2. **Idea count:** Give the 5 to 7 strongest ideas, chosen for quality over quantity. Add one line on what else was considered.
3. **Ranking table:** Add a ranking table with one row per idea and these columns: `Idea`, `Novelty`, `Feasibility`, `Impact`, `Rank`.
   - Use **High / Medium / Low** consistently across `Novelty`, `Feasibility`, and `Impact` (High = strong/actionable on that axis now; Medium = promising with a real obstacle; Low = weak on that axis).
   - Default: rank by novelty.
   - If the user asks to rank by feasibility or impact, or to weight axes (for example "feasibility counts double"), re-rank and reorder the ideas to match.
   - Always state which axis or weighting produced the order.
4. **Per-idea breakdown (in this order):**
   - **Name**
   - **TL;DR:** 1 to 3 plain-language sentences (what the idea is and what it changes)
   - **Motivation:** why the problem matters and what is missing today. Do not describe prior methods here.
   - **Existing work:** only the closest prior approaches and the specific gap this idea fills. Do not repeat the motivation. Search the web first. Do not cite papers from memory. Flag any uncertainty about novelty. If web search is unavailable in the current session, still deliver the full idea list, mark novelty `[unverified — no web search]`, list the search queries the user should run, and do not cite papers from memory.
   - **Method**
   - **Experiment**
   - **Risks**
   - **How to test it quickly**
5. End with a final line starting with bold **Next:** (one action doable in under 2 minutes).
