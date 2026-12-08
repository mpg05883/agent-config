---
name: give-me-command
description: "Provide copy-paste-ready bash command(s) to run X instead of executing X. Use for /give-me-command or requests like 'give me a command to run X'."
---

Provide copy-paste-ready bash command(s) for the requested task. Deliver only the command(s); leave executing them to the user.

1. **Inspect context read-only when relevant:** Check local configs, scripts, paths, or CLI flags so the command uses real paths and arguments. Mark any missing user-specific values with explicit `<PLACEHOLDER>` tokens.
2. **Lead with a `bash` fenced code block** ready to copy and paste verbatim.
3. **Recognize multi-command workflows:** When `X` requires multiple bash commands (such as environment activation, directory changes, prerequisites, or a follow-up check), list them in execution order. Use separate lines when steps are independent, chain with `&&` when later steps depend on earlier success, or split into short numbered `bash` blocks when the user must inspect output or switch environments between steps.
4. **Keep explanations minimal:** Put only runnable commands inside the block. Add 1–3 short bullets underneath only for `<PLACEHOLDER>` definitions, non-obvious flags, or destructive warnings.
