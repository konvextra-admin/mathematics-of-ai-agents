# Formalized agent: sample-agent

## Provenance

| Field | Value |
|-------|--------|
| Root | `formalize_sdk_agents/examples/sample-agent-tree` |
| Additional files | — |
| Output | `formalize_sdk_agents/examples/sample-agent-agent-formalized.md` |
| Date | 2025-12-17 |
| Agent kind | hybrid (auto-detect high; override none) |
| Implementation framework | LangChain (exemplar) |
| Model reference | [KONVEXTRA_AGENTS.md](../../KONVEXTRA_AGENTS.md) · [worker-orchestrator-model.md](../reference/worker-orchestrator-model.md) |

## Informal summary

Hybrid sample agent: macro DAG over `tasks.json` (`research` → `summarize`). Vertex `research` runs tool **T1** (`path_check`) then may invoke skill **K1** (repo exemplar `validate-and-summarize-doc`). Vertex `summarize` completes when research succeeded. Entry: `driver.py` / synthesized `run_orchestrator`.

## Source inventory

| Path | Role guess | Size | Notes |
|------|------------|------|-------|
| sample-agent-tree/driver.py | driver | small | Macro scheduler + per-vertex W |
| sample-agent-tree/tasks.json | config | small | G edges |
| sample-agent-tree/skills/mini-skill/SKILL.md | skill | small | Tree-local skill |
| sample-agent-tree/tools/path_check.py | tool | small | tool_core |
| sample-agent-tree/hooks/hooks.json | hook | small | postToolUse audit |

## Classification

| Signal | Points to |
|--------|-----------|
| `tasks.json` with `depends_on` | orchestrator |
| `run_vertex_research` loop in driver.py | worker per vertex |
| Linear vertex order in `run_driver` | hybrid macro G |

**Chosen kind:** hybrid

## Component registry

| Id | Kind | Source input | Formalized | Synthesized .py | Synthesis manifest | Ingress |
|----|------|--------------|------------|-----------------|-------------------|---------|
| K1 | skill | examples/sample-skill.md | examples/sample-skill-formalized.md | synthesize_sdk_agents/examples/sample-skill-synthesized.py | synthesize_sdk_agents/examples/sample-skill-synthesis.md | run_skill |
| T1 | tool | sample-agent-tree/tools/path_check.py | examples/sample-tool-formalized.md (exemplar bind) | synthesize_sdk_agents/examples/sample-tool-synthesized.py | synthesize_sdk_agents/examples/sample-tool-synthesis.md | tool_core |
| H1 | hook | sample-agent-tree/hooks/hooks.json | examples/sample-hook-formalized.md | synthesize_sdk_agents/examples/sample-hook-synthesized.py | synthesize_sdk_agents/examples/sample-hook-synthesis.md | on_event |

## Orchestrator specification (macro G)

### Tuple

```text
G = (V, E)
```

- **V:** research, summarize
- **E:** (research, summarize)

### Vertices

| Vertex | Worker / module | Completion predicate | On failure |
|--------|-----------------|----------------------|------------|
| research | W_research | tool ok ∧ optional K1 SUCCESS | abort macro |
| summarize | W_summarize | c.research_done | abort macro |

### Edges

| From | To | Meaning |
|------|-----|---------|
| research | summarize | summarize requires research SUCCESS |

### Topological order

research, summarize

### Scheduling diagram

```mermaid
flowchart LR
  research --> summarize
```

## Worker specification (vertex W_research)

### Tuple

```text
W = (S, C, Σ, Δ, s₀, F)
```

- **S:** INIT, CHECK_PATH, INVOKE_K, SUCCESS, FAILURE
- **C:** path, research_done, tool_outcome
- **Σ:** START, TOOL_OK, TOOL_FAIL, K_SUCCESS, K_FAILURE
- **s₀:** INIT
- **F:** SUCCESS, FAILURE

### State inventory

| State | Intent | Context read | Context write | Admissible events | Registry refs |
|-------|--------|--------------|---------------|-------------------|---------------|
| INIT | Load path | path | — | START | — |
| CHECK_PATH | Run T1 | path | tool_outcome | TOOL_OK, TOOL_FAIL | T1 |
| INVOKE_K | Optional K1 | path | research_done | K_SUCCESS, K_FAILURE | K1 |
| SUCCESS | Terminal | research_done | — | — | — |
| FAILURE | Terminal | — | — | — | — |

### Transition table

| From | Event / guard | Context update | To | Δ row |
|------|---------------|----------------|-----|-------|
| INIT | START | — | CHECK_PATH | 1 |
| CHECK_PATH | TOOL_OK | tool_outcome := o | INVOKE_K | 2 |
| CHECK_PATH | TOOL_FAIL | — | FAILURE | 3 |
| INVOKE_K | K_SUCCESS | research_done := true | SUCCESS | 4 |
| INVOKE_K | K_FAILURE | — | FAILURE | 5 |

### Context model

| Field | Worker | External | In P(s,c) |
|-------|--------|----------|-----------|
| path | yes | file | no |
| research_done | yes | — | no |

### State diagram

```mermaid
flowchart LR
  INIT --> CHECK_PATH
  CHECK_PATH -->|ok| INVOKE_K
  CHECK_PATH -->|fail| FAILURE
  INVOKE_K -->|SUCCESS| SUCCESS
  INVOKE_K -->|FAILURE| FAILURE
```

## Worker specification (vertex W_summarize)

### Tuple

**W_summarize:** S = {VERIFY, SUCCESS, FAILURE}, s₀ = VERIFY, F = {SUCCESS, FAILURE}.

| From | Guard | To | Δ row |
|------|-------|-----|-------|
| VERIFY | c.research_done | SUCCESS | 1 |
| VERIFY | ¬c.research_done | FAILURE | 2 |

## Agent composition mapping

| Source artifact | Konvextra role | W / G | Notes |
|-----------------|----------------|-------|-------|
| tasks.json | G edges | macro | acyclic |
| driver.py:run_driver | scheduler | G | topo order |
| driver.py:run_vertex_research | W_research | vertex research | uses T1 |
| tools/path_check.py | T | CHECK_PATH | registry T1 |

## Reference implementation (agent driver sketch)

```python
# Imports registry T1, K1 at synthesis time — sketch only.
# run_orchestrator loads tasks.json and runs vertices in topological order.

def run_orchestrator(spec, deps=None):
    # ORCHESTRATOR: macro G over tasks.json
    c = {"path": spec["path"]}
    vertex_status = {}
    # VERTEX: research | W_research
    status, c = run_vertex_research(c, deps)
    vertex_status["research"] = status
    if status != "SUCCESS":
        return {"status": "FAILURE", "vertex_status": vertex_status, "c": c}
    # VERTEX: summarize | W_summarize
    status, c = run_vertex_summarize(c)
    vertex_status["summarize"] = status
    final = "SUCCESS" if status == "SUCCESS" else "FAILURE"
    return {"status": final, "vertex_status": vertex_status, "c": c}
```

## Gaps and instruction-only regions

| Location | Issue | Recommendation |
|----------|-------|----------------|
| mini-skill/SKILL.md | Not wired in registry (K1 uses repo sample-skill) | Formalize mini-skill if tree-local K required |
| driver import path | Instructional only | Resolved in synthesized module |

## Non-goals

- Not a full Konvextra runtime or LangGraph deployment
- Hook H1 not invoked in synthesized exemplar driver loop (documented boundary only)

## Next step

`/synthesize-agent formalize_sdk_agents/examples/sample-agent-agent-formalized.md --framework langchain`