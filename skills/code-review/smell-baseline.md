# Code Review Smell Baseline

Optional judgement-call heuristics (Fowler, _Refactoring_, ch. 3) for the **Standards** review axis.

- **Repo overrides:** A documented repo standard always wins; suppress any smell the repo endorses.
- **Judgement calls only:** Label each as a heuristic ("possible Feature Envy"), never a hard violation. Skip anything automated linters/typecheckers already enforce.

- **Mysterious Name:** function, variable, or type whose name hides what it does → rename; if no honest name comes, design is murky.
- **Duplicated Code:** same logic shape repeated across hunks/files → extract shared helper.
- **Feature Envy:** method reaches into another object's data more than its own → move method onto the envied data.
- **Data Clumps:** same few fields/params always travel together → bundle into one type.
- **Primitive Obsession:** primitive/string standing in for a domain concept → give it a small type.
- **Repeated Switches:** same type-dispatch `switch`/`if` cascade repeated → polymorphism or shared map.
- **Shotgun Surgery:** one logical change forces scattered edits across many files → gather into one module.
- **Divergent Change:** one module edited for several unrelated reasons → split by reason to change.
- **Speculative Generality:** abstractions/hooks added for unrequested future needs → delete and inline.
- **Message Chains:** long `a.b().c().d()` chains coupling caller to structure → hide behind one method.
- **Middle Man:** class/function that mostly delegates onward → remove, call target directly.
- **Refused Bequest:** subclass ignores/overrides most inherited behavior → prefer composition.

## Structural maintainability heuristics

Adapted from Cursor's thermo-nuclear code quality review. Same rules as above: judgement calls, labelled as heuristics, repo standards win. Weigh them against research code, where throwaway scripts are fine and only code that others import or rerun needs this bar.

- **Missed simplification:** a restructuring would delete whole branches, flags, modes, or helper layers instead of tidying them. Prefer deleting complexity over moving it. A refactor that rearranges code without cutting the concepts a reader must hold is not a win.
- **File growth:** the diff pushes a file from under about 1000 lines to over it. Ask whether to split first. Flag, don't block, in experiment scripts.
- **Bolted-on branching:** new special-case `if`s, one-off booleans, or nullable modes added to an unrelated flow (for example, a config flag checked in several places of a training loop). Push the logic behind its own function, class, or module.
- **Logic in the wrong layer:** feature-specific code leaking into shared modules, or implementation details leaking through an interface. Move it to the module that owns the concept.
- **Bespoke helper:** a near-duplicate of a utility the repo already has. Reuse the existing one.
- **Contract-hiding types:** `Any`, `cast`, `# type: ignore`, untyped dict configs, or `Optional` params that obscure the real invariant. Make the boundary explicit (dataclass, `TypedDict`, required arg).
- **Pass-through wrappers:** thin wrappers or identity helpers that add indirection without clarity (overlaps Middle Man). Delete them.
- **Silent fallbacks:** a default or `try/except` that papers over an unclear invariant. Make the boundary fail loudly.
- **Non-atomic updates:** related writes that can leave state half-applied (metrics and checkpoint written separately, partial output files). Write to a temp path and rename, or restructure into one step.
- **Needless serial work:** independent work run one after another where parallel is simpler and clearer. Don't micro-optimize.

**Review posture:** do not approve only because behavior looks correct. Report a few high-conviction structural findings first, and skip cosmetic nits when larger structural issues exist. "Rename this" is not enough feedback when the issue is structure.
