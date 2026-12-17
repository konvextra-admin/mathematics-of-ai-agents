---
name: synthesize-agent
description: >-
  Implements a formalized agent markdown file into LangChain or Strands Python with
  run_agent or run_orchestrator ingress, registry imports, formal-model comment annotations,
  and an agent synthesis manifest. Use with /synthesize-agent, --framework, and paths
  ending in -agent-formalized.md from formalize-agent.
disable-model-invocation: true
---

# synthesize-agent

Reads **only** `*-agent-formalized.md` (from [formalize-agent](../../formalize-agent/SKILL.md)) and writes:

- `<stem>-agent-synthesized.py`
- `<stem>-agent-synthesis.md`

(stem is the formalized filename without `-agent-formalized.md` suffix.)

References: [reference.md](reference.md), [synthesize_sdk_agents/](../../../synthesize_sdk_agents/).

## Invocation

```text
/synthesize-agent <path/to/stem-agent-formalized.md> --framework langchain|strands|lc [--out-dir <dir>]
```

| Flag | Required | Meaning |
|------|----------|---------|
| `--framework` | **Yes** | `langchain`, `lc`, or `strands` |
| `--out-dir` | No | Default: same directory as formalized file |

If `--framework` is missing, ask once—do not default.

## Validate input

Stop unless the file contains:

- `## Component registry`
- `## Classification` or provenance **Agent kind**
- `## Worker specification` and/or `## Orchestrator specification`
- `### Transition table` (worker) and/or `### Edges` (orchestrator)

Otherwise direct user to `/formalize-agent`.

Registry rows must list synthesized `.py` paths that exist, unless the formalized doc marks the row as **stub** under Gaps.

## Workflow

```text
- [ ] A. Parse flags and validate agent formalized markdown
- [ ] B. Extract kind, W and/or G tables, registry, DECIDE states
- [ ] C. Map to agent-boundaries driver contract
- [ ] D. Generate -agent-synthesized.py with formal-model comments
- [ ] E. Write -agent-synthesis.md manifest
- [ ] F. Cross-check manifest vs .py entrypoints and registry imports
```

## Phase D — Generate Python

Follow [agent-boundaries.md](../../../synthesize_sdk_agents/reference/agent-boundaries.md):

**Worker kind**

- `run_agent(task_input, deps=None) -> (status, c)`
- `delta(state, c, event, registry)` mirroring transition table rows
- Comment before each state branch: `# STATE: <id> | Δ row <n> | DECIDE` when applicable
- When formalized doc includes **W_G**, add macro comments: `# MACRO: EVALUATE | A(y,g) | Δ row <n>` on acceptance branches
- Import `run_skill`, `tool_core`, `on_event`, gateways per registry—call, do not reimplement

**Orchestrator / hybrid**

- `run_orchestrator(spec, deps=None) -> dict` with `status`, `vertex_status`, `c`
- Topological ranks from formalized order; `should_skip` from skip-on-failure policy
- Comment per vertex: `# VERTEX: <id> | G | registry <K1>`

**Framework**

- DECIDE states: [framework-patterns.md](../../../synthesize_sdk_agents/reference/framework-patterns.md)
- Deterministic states: plain Python

**Code rules:** no nested functions; no type hints on application functions; CoT step comments in each function; pydantic only for structured proposal schemas.

Top-of-file block:

```text
# INGRESS: run_agent(...) or run_orchestrator(...)
# EGRESS: status in F or orchestrator status map
# FRAMEWORK: langchain|strands
# KIND: worker|orchestrator|hybrid
# REGISTRY: see -agent-synthesis.md
```

## Phase E — Manifest

Use [output-template-agent-synthesis.md](../../../synthesize_sdk_agents/reference/output-template-agent-synthesis.md). Include formal model → code map table and mermaid wiring diagram.

## Example

[sample-agent-agent-formalized.md](../../../formalize_sdk_agents/examples/sample-agent-agent-formalized.md) → [sample-agent-agent-synthesized.py](../../../synthesize_sdk_agents/examples/sample-agent-agent-synthesized.py) + [sample-agent-agent-synthesis.md](../../../synthesize_sdk_agents/examples/sample-agent-agent-synthesis.md).

Walkthrough: [AGENT_CONVERT_EXAMPLE.md](../../../formalize_sdk_agents/AGENT_CONVERT_EXAMPLE.md).