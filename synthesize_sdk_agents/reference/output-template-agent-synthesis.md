# Output template: `<stem>-agent-synthesis.md`

Manifest for [synthesize-agent](../../.cursor/skills/synthesize-agent/SKILL.md). Based on [output-template-synthesis.md](output-template-synthesis.md).

```markdown
# Synthesis manifest: {{AGENT_NAME}}

## Provenance

| Field | Value |
|-------|--------|
| Formalized source | `{{AGENT_FORMALIZED_PATH}}` |
| Agent kind | {{worker \| orchestrator \| hybrid}} |
| Framework | {{langchain \| strands}} |
| Synthesized module | `{{AGENT_PY_PATH}}` |
| Date | {{ISO_DATE}} |

## Ingress

| Entrypoint | When caller invokes | Arguments |
|------------|---------------------|-----------|
| run_agent(...) | Worker-style agent | task_input, optional deps |
| run_orchestrator(...) | DAG-style agent | spec dict, optional deps |

## Egress

| Return | Meaning |
|--------|---------|
| status | Terminal from formalized **F** or orchestrator completion |
| c / vertex_status | Context and per-vertex outcomes for callers |

## Component registry imports

| Registry id | Module path | Symbol(s) used by agent driver |
|-------------|-------------|-------------------------------|
| K1 | `...-synthesized.py` | run_skill |
| T1 | ... | tool_core, make_langchain_tool |
| ... | ... | ... |

## Formal model → code map

| Formal id | Location in `-agent-synthesized.py` |
|-----------|--------------------------------------|
| W state PROPOSE_READ | function delta branch / comment block |
| G vertex research | run_vertex case / comment block |
| Δ row 4 | line range or function name |

## Wiring diagram

```mermaid
flowchart TB
  Driver[agent-synthesized.py]
  K1[skill module]
  T1[tool module]
  Driver --> K1
  Driver --> T1
```

## Dependencies

- Python packages: ...
- Environment: OPENAI_API_KEY, OPENAI_MODEL when DECIDE states exist

## Wiring example

```python
from pathlib import Path
# import registry modules ...
status, c = run_agent({"path": "..."})
```

## Non-goals

- Not a full Konvextra runtime, LangGraph graph export, or MCP server host
- Does not replace per-component synthesis manifests under registry rows
```