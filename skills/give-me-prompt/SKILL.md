---
name: give-me-prompt
description: "Draft a copy-paste-ready prompt for an agent or LLM instead of running the task. Use for /give-me-prompt or requests like 'give me a prompt to do X'."
---

Draft a copy-paste-ready prompt that instructs an agent or LLM to perform the requested task. Deliver only the drafted prompt; leave executing the task to the target model.

1. **Lead with one fenced code block** containing the complete prompt, ready to paste verbatim with zero commentary inside or before it.
2. **Structure the prompt around four elements:**
   - **Goal and scope:** state the exact outcome and boundaries.
   - **Inputs and context:** include concrete details from the request, and mark missing specifics with explicit `<PLACEHOLDER>` tokens.
   - **Positive constraints:** state the target behaviors and standards to follow directly (pair any hard guardrail with the positive behavior it protects).
   - **Checkable definition of done:** specify the exact output format, verification check, or acceptance criterion that proves completion.
3. **Keep the prompt lean:** cut roleplay filler, throat-clearing, and no-op instructions the target model already follows by default.
4. **Surface optional tweaks below the code block:** when 1–3 choices would materially change the prompt (such as target tool, audience, or depth), commit to the best-guess default in the prompt first and list those short tweaks underneath.
