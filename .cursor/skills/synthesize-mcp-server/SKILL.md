---
name: synthesize-mcp-server
description: Implements a formalized MCP server markdown file into a Python client gateway with permitted_call, list_exposed_tools, dispatch, and a synthesis manifest. Use with /synthesize-mcp-server, --framework, and -formalized.md from formalize-mcp-server.
disable-model-invocation: true
---

# synthesize-mcp-server

Input: **`*-formalized.md`** from [formalize-mcp-server](../../formalize-mcp-server/SKILL.md).

Output: `<stem>-synthesized.py`, `<stem>-synthesis.md`.

## Invocation

```text
/synthesize-mcp-server <path/to/stem-formalized.md> --framework langchain|strands|lc [--out-dir <dir>]
```

Require `--framework`; if omitted, ask once. (Gateway logic is mostly framework-agnostic; manifest notes any DECIDE/exposure helpers.)

## Validate input

Must include **Cap(M)** and **permitted_call** / policy table. Else → `/formalize-mcp-server`.

## Generate `McpClientGateway` (or named module)

Per [agent-boundaries.md](../../../synthesize_sdk_agents/reference/agent-boundaries.md):

| Method | Role |
|--------|------|
| `configure(task_scope)` | Bind **A_allowed** identifiers |
| `list_exposed_tools()` | Filter for **P(s,c)** — not full server list |
| `permitted_call(name, arguments)` | Guard before call |
| `dispatch(name, arguments)` | Returns observation or `DENIED` |

Ingress/egress comments at module top. Link `beforeMCPExecution` hook in manifest ([HOOK_CONVERT_EXAMPLE.md](../../../formalize_sdk_agents/HOOK_CONVERT_EXAMPLE.md)).

## Code rules

No nested functions; no type hints on drivers; CoT comments. Mock `call_tool` injectable for tests.

## Example

[sample-mcp-formalized.md](../../../formalize_sdk_agents/examples/sample-mcp-formalized.md) → [sample-mcp-synthesized.py](../../../synthesize_sdk_agents/examples/sample-mcp-synthesized.py).