---
name: synthesize-tool
description: Implements a formalized tool markdown file into LangChain or Strands tool bindings plus pure tool_core and a synthesis manifest with apply_tool_result egress wiring. Use with /synthesize-tool, --framework, and -formalized.md from formalize-tool.
disable-model-invocation: true
---

# synthesize-tool

Input: **`*-formalized.md`** from [formalize-tool](../../formalize-tool/SKILL.md).

Output: `<stem>-synthesized.py`, `<stem>-synthesis.md`.

## Invocation

```text
/synthesize-tool <path/to/stem-formalized.md> --framework langchain|strands|lc [--out-dir <dir>]
```

Require `--framework`; if omitted, ask once.

## Validate input

Must define **X**, **O**, and worker integration (or Tool specification section). Else → `/formalize-tool`.

## Generate module

1. **`tool_core(x, env=None)`** — pure **T**; returns outcome dict; must not set worker state.
2. **`apply_tool_result(state, c, outcome)`** — stub showing how **W** uses observation in **Δ**.
3. **Framework factory:**
   - `make_langchain_tool()` → `StructuredTool.from_function(tool_core, ...)`
   - `make_strands_tool()` → `@tool` wrapper per [framework-patterns.md](../../../synthesize_sdk_agents/reference/framework-patterns.md)

## Manifest

Ingress: `tool_core` / factory name. Egress: outcome shape. Wiring: worker branch after `invoke`.

## Code rules

No nested functions; no type hints on drivers; CoT comments.

## Example

[sample-tool-formalized.md](../../../formalize_sdk_agents/examples/sample-tool-formalized.md) → [sample-tool-synthesized.py](../../../synthesize_sdk_agents/examples/sample-tool-synthesized.py).