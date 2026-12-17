---
name: synthesize-hook
description: Implements a formalized hook markdown file into Python with should_act and on_event ingress/egress and a synthesis manifest. Use with /synthesize-hook, --framework langchain or strands, and -formalized.md from formalize-hook.
disable-model-invocation: true
---

# synthesize-hook

Input: **`*-formalized.md`** from [formalize-hook](../../formalize-hook/SKILL.md).

Output: `<stem>-synthesized.py`, `<stem>-synthesis.md` (default beside input; `--out-dir` optional).

## Invocation

```text
/synthesize-hook <path/to/stem-formalized.md> --framework langchain|strands|lc [--out-dir <dir>]
```

Require `--framework`; if omitted, ask once.

## Validate input

Must include **Hook specification** with event **E**, guard **g**, intervention **I**. Else stop → `/formalize-hook`.

## Workflow A–F

1. Parse flags; read formalized hook spec and guard table.
2. Implement `should_act(event_id, state, c, observation) -> bool`.
3. Implement `run_intervention(...)` for **I** when guard true.
4. **`on_event(...)` ingress** → **`{"continue": bool, ...}` egress** per [agent-boundaries.md](../../../synthesize_sdk_agents/reference/agent-boundaries.md).
5. Framework **langchain/strands**: hooks are usually plain Python; use adapters only if formalized DECIDE hook (rare).
6. Manifest: optional Cursor stdin/stdout `main()` adapter documented, not required to execute.

Deny gates: `continue=False` only when formalized as enforcement hook.

## Code rules

No nested functions; no type hints on drivers; CoT comments; top block lists INGRESS/EGRESS.

## Example

[sample-hook-formalized.md](../../../formalize_sdk_agents/examples/sample-hook-formalized.md) → [sample-hook-synthesized.py](../../../synthesize_sdk_agents/examples/sample-hook-synthesized.py).