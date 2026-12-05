---
name: codebase-design
description: "Design deep, testable modules and sketch clean interfaces before writing code. Use when designing or refactoring a module's interface, deciding module boundaries/signatures/types, finding deepening opportunities, making Python/ML modules more reusable and testable, or when jumping to code would lock in the wrong shape."
---

# Codebase Design

Design **deep modules**: a lot of behaviour behind a small interface, placed at a clean seam, testable through that interface. Use this workflow and vocabulary whenever designing or restructuring reusable modules.

## Before writing code (Sketch Twice)

1. **Trace what the change touches** (callers, configs, data/tensor shapes, state owners).
2. **Sketch two different shapes** (types, signatures, module boundaries) and pick the one where each piece of state has one owner, each task has one supported way, and callers need to know least. For large or contested designs, spawn 2–3 fresh subagents in parallel to brainstorm radically different interfaces and compare them (see [DESIGN-IT-TWICE.md](DESIGN-IT-TWICE.md)).
3. **Track deviations honestly.** As implementation fills in, compare accepted deviations against the saved sketch. Update the sketch when the user accepts a change — never silently rewrite the sketch just to justify what was implemented.

## Glossary

Use these terms consistently:

**Module**: anything with an interface and an implementation (a function, class, Python module, or subpackage).

**Interface**: everything a caller must know to use the module correctly — type signatures, tensor shapes/dtypes, invariants, ordering constraints, error modes, required config, and performance characteristics.

**Implementation**: what's inside a module, its body of code. Distinct from **Adapter** (what fills a seam slot).

**Depth**: leverage at the interface. A module is **deep** when substantial behaviour sits behind a small interface, **shallow** when the interface is nearly as complex as the implementation.

**Seam** _(Michael Feathers)_: a place where you can alter behaviour without editing in that place; the location at which a module's interface lives.

**Adapter**: a concrete implementation that satisfies an interface at a seam.

**Leverage**: more capability per unit of interface a caller or test has to learn.

**Locality**: change, bugs, knowledge, and verification concentrate in one place rather than spreading across callers.

## Deep vs shallow

**Deep module** = small interface + substantial hidden implementation (aim for this):
- Can I reduce the number of public functions/methods?
- Can I simplify the parameters?
- Can I hide more complexity (batching, padding, I/O, state) inside?

**Shallow module** = large interface + thin pass-through implementation (avoid).

## Principles

- **Depth is a property of the interface, not the implementation.** A deep module can be internally composed of small, testable parts without exposing them publicly.
- **The deletion test.** Imagine deleting the module. If complexity vanishes, it was a useless pass-through. If complexity reappears across N callers, it earns its keep.
- **The interface is the test surface.** Callers and tests cross the same seam. If you want to test *past* the interface, the module is probably the wrong shape.
- **One adapter means a hypothetical seam. Two adapters means a real one.** Don't introduce an abstraction/port unless something actually varies across it (e.g., production vs. fast in-memory test).
- **Redesign instead of patching** if workarounds repeat.

## Designing for testability

1. **Accept dependencies, don't hardcode them.** Pass configs, datasets, loaders, or file paths in as arguments instead of reading globals or hardcoded paths inside the function.
2. **Return results, don't mutate hidden state.** Prefer pure functions returning tensors/dicts/metrics over in-place side effects.
3. **Small surface area.** Fewer entry points and fewer params mean simpler, sturdier tests.

## Going deeper

- **Deepening a cluster given its dependencies:** see [DEEPENING.md](DEEPENING.md) (dependency categories, seam discipline, and replace-don't-layer testing).
- **Exploring radically different interfaces:** see [DESIGN-IT-TWICE.md](DESIGN-IT-TWICE.md).
