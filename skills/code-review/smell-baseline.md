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
