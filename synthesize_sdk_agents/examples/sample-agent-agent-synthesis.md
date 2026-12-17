# Synthesis manifest: sample-agent

## Provenance

| Field | Value |
|-------|--------|
| Formalized source | `formalize_sdk_agents/examples/sample-agent-agent-formalized.md` |
| Agent kind | hybrid |
| Framework | langchain |
| Synthesized module | `synthesize_sdk_agents/examples/sample-agent-agent-synthesized.py` |
| Date | 2025-12-17 |

## Ingress

| Entrypoint | When caller invokes | Arguments |
|------------|---------------------|-----------|
| run_orchestrator(spec, deps=None) | Hybrid DAG driver | spec with `path`, optional `repo_root` |

## Egress

| Return | Meaning |
|--------|---------|
| status | SUCCESS \| FAILURE for macro run |
| vertex_status | Per-vertex completion map |
| c | Shared context dict |

## Component registry imports

| Registry id | Module path | Symbol(s) used |
|-------------|-------------|----------------|
| K1 | synthesize_sdk_agents/examples/sample-skill-synthesized.py | run_skill |
| T1 | formalize_sdk_agents/examples/sample-agent-tree/tools/path_check.py | tool_core |

## Formal model → code map

| Formal id | Location in sample-agent-agent-synthesized.py |
|-----------|-----------------------------------------------|
| G vertex research | run_vertex_research |
| W CHECK_PATH Δ row 2 | tool_core call in run_vertex_research |
| W INVOKE_K Δ row 4 | run_skill call |
| G vertex summarize | run_vertex_summarize |

## Wiring diagram

```mermaid
flowchart TB
  Driver[sample-agent-agent-synthesized.py]
  K1[sample-skill-synthesized.py]
  T1[path_check.py]
  Driver --> K1
  Driver --> T1
```

## Dependencies

- Python 3.10+
- Optional: langchain stack when K1 DECIDE path runs (see sample-skill-synthesis.md)

## Wiring example

```python
from synthesize_sdk_agents.examples import sample_agent_agent_synthesized as agent

result = agent.run_orchestrator(
    {"path": "formalize_sdk_agents/examples/sample-skill.md", "repo_root": "."}
)
```

## Non-goals

- Not a LangGraph export
- Hook H1 on_event not wired in exemplar driver