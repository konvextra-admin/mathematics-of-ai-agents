# Synthesis conversion example: formalized → framework module → worker wiring

Extends [SKILL_CONVERT_EXAMPLE.md](../formalize_sdk_agents/SKILL_CONVERT_EXAMPLE.md) with layer 3–4: **`synthesize-*`** on `*-formalized.md`.

## Pipeline

```text
SKILL.md  --/formalize-skill-->  sample-skill-formalized.md
         --/synthesize-skill --framework langchain-->  sample-skill-synthesized.py
                                                   +  sample-skill-synthesis.md
         --> parent coding_worker imports run_skill
```

## Command

```text
/synthesize-skill formalize_sdk_agents/examples/sample-skill-formalized.md --framework langchain
```

Optional:

```text
--out-dir synthesize_sdk_agents/out/langchain
```

## Ingress / egress (skill K)

From [agent-boundaries.md](reference/agent-boundaries.md):

- **Ingress:** `run_skill(initial_path, ...)`
- **Egress:** `(status, c)` with `status in {SUCCESS, FAILURE}`

Parent **W** must branch on `status`; see wiring in [sample-skill-synthesis.md](examples/sample-skill-synthesis.md).

## Framework split

| `--framework` | DECIDE (SUMMARIZE) | Deterministic states |
|---------------|-------------------|----------------------|
| langchain | `ChatOpenAI` + `with_structured_output` | `subprocess`, guards in `delta` |
| strands | `Agent` + `structured_output_model` per proposal | same |

Use [framework-patterns.md](reference/framework-patterns.md) when generating Strands variants.

## Composition with prove-it / tools

A `coding_worker` may:

1. `BUILD` edits in **W**
2. Call `run_skill` or embedded tools via [sample-tool-synthesized.py](examples/sample-tool-synthesized.py)
3. Invoke `on_event` hook from [sample-hook-synthesized.py](examples/sample-hook-synthesized.py) after tool observation
4. Gate MCP via [sample-mcp-synthesized.py](examples/sample-mcp-synthesized.py)

See [COMPONENTS.md](../formalize_sdk_agents/COMPONENTS.md) composition diagram.

## Other components

| Component | Synthesize skill | Formalized exemplar |
|-----------|------------------|---------------------|
| Hook | `/synthesize-hook` | [sample-hook-formalized.md](../formalize_sdk_agents/examples/sample-hook-formalized.md) |
| Tool | `/synthesize-tool` | [sample-tool-formalized.md](../formalize_sdk_agents/examples/sample-tool-formalized.md) |
| MCP server | `/synthesize-mcp-server` | [sample-mcp-formalized.md](../formalize_sdk_agents/examples/sample-mcp-formalized.md) |

## Agent synthesis layer

After component modules exist, wire them into a driver:

```text
/formalize-agent --root … --framework langchain
  → sample-agent-agent-formalized.md
/synthesize-agent formalize_sdk_agents/examples/sample-agent-agent-formalized.md --framework langchain
  → sample-agent-agent-synthesized.py + sample-agent-agent-synthesis.md
```

Walkthrough: [AGENT_CONVERT_EXAMPLE.md](../formalize_sdk_agents/AGENT_CONVERT_EXAMPLE.md). Manifest template: [output-template-agent-synthesis.md](reference/output-template-agent-synthesis.md).

## Further reading

- [synthesize_sdk_agents/README.md](README.md)
- [COMMANDS.md](../formalize_sdk_agents/COMMANDS.md)
- [COMPONENTS.md §3b Synthesis](../formalize_sdk_agents/COMPONENTS.md)
- [COMPONENTS.md §3c Agent assembly](../formalize_sdk_agents/COMPONENTS.md)