---
name: how
description: "Explain how a subsystem works, trace runtime/data flow, or answer placement/ownership questions ('where should this live', 'which module owns this') with concrete file:line pointers."
---

# How

Explore the codebase read-only to answer "how does X work?" or placement/ownership questions. If the scope is ambiguous, state your interpretation and explore.

1. **Explore read-only:** Inspect directly for narrow questions, or spawn a read-only subagent (`research` / `Explore`) for broad cross-subsystem exploration.
2. **Explain for a senior engineer:** Cover architecture, runtime/data flow, and ownership boundaries clearly enough that the reader can work in the area confidently. Cite concrete `file:line` pointers.
3. **Reconcile and tailor:** Verify any subagent findings against the user's actual question and present a direct, scannable explanation.
