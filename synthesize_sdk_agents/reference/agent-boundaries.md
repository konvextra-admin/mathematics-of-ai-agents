# Agent ingress / egress contracts

Synthesized modules must expose these boundaries so a Konvextra **worker W** (or orchestrator vertex) can wire them without mixing **Δ** with tools, hooks, or MCP policy.

Document each entrypoint in:

1. Module docstring and top-of-file comment block
2. `*-synthesis.md` manifest (see [output-template-synthesis.md](output-template-synthesis.md))

## Skill K (sub-EFSM)

| Direction | Contract |
|-----------|----------|
| **Ingress** | `run_skill(task_input, ask_user_for_path=None, run_extract=None, ...) -> (status, c)` |
| **Egress** | `status` in terminals from formalized **F_K**; `c` dict with observations for parent |
| **Must not** | Set parent worker `state`; only return to caller |

Parent **W** pattern:

```python
status, c = run_skill(task_input, deps...)
if status == "SUCCESS":
    parent_state = "NEXT"
else:
    parent_state = "FAILURE"
```

## Tool T

| Direction | Contract |
|-----------|----------|
| **Ingress** | `tool_core(x, env=None) -> outcome_dict` (pure); optional `make_langchain_tool()` / `make_strands_tool()` |
| **Egress** | Outcome **o** with `ok` / payload fields; optional `env_after` |
| **Must not** | Assign worker control `state` inside `tool_core` |

Worker consumes via `apply_tool_result(state, c, outcome) -> (state, c)` (stub in synthesis manifest).

## Hook H

| Direction | Contract |
|-----------|----------|
| **Ingress** | `on_event(event_id, state, c, observation) -> hook_result_dict` |
| **Egress** | `{"continue": bool, "deny_reason": optional str}`; side effect **I** only when `should_act(...)` |
| **Must not** | Choose worker `state` unless formalized as deny gate (then only `continue=False`) |

Optional Cursor adapter: `main()` reading stdin JSON, printing stdout JSON—document in manifest only.

## MCP client gateway M

| Direction | Contract |
|-----------|----------|
| **Ingress** | `configure(task_scope)`, `list_exposed_tools()`, `dispatch(name, arguments)` |
| **Egress** | Tool observation dict or `"DENIED"` string constant |
| **Must not** | Expose full `Cap(M)` to model without `expose_to_model()` filter |

Pair with `beforeMCPExecution` hook ([HOOK_CONVERT_EXAMPLE.md](../../formalize_sdk_agents/HOOK_CONVERT_EXAMPLE.md)).

## Agent driver (W or G scheduler)

Top-level module from [synthesize-agent](../../.cursor/skills/synthesize-agent/SKILL.md). Wires registry imports from `*-agent-formalized.md`.

| Direction | Contract |
|-----------|----------|
| **Ingress (worker)** | `run_agent(task_input, deps=None) -> (status, c)` |
| **Ingress (orchestrator)** | `run_orchestrator(spec, deps=None) -> result_dict` with keys `status`, `vertex_status`, `c` |
| **Egress** | `status` in **F** from formalized **W**, or orchestrator `SUCCESS` \| `PARTIAL` \| `FAILURE`; `c` holds cross-vertex observations |
| **Must wire** | Import `run_skill`, `tool_core`, `on_event`, gateway classes from child `*-synthesized.py` per registry—do not inline component Δ inside tool bodies |
| **Must not** | Reimplement formalized transitions inside a tool hook callback; keep **Δ** in `delta()` / `run_agent` loop |

Worker loop pattern:

```python
state, c = s0, initial_context(task_input)
while state not in F:
    state, c = delta(state, c, event, registry=REGISTRY)
```

Orchestrator pattern:

```python
for rank in topological_ranks(G):
    for v in rank:
        if should_skip(v, vertex_status):
            continue
        vertex_status[v] = run_vertex(v, spec, registry=REGISTRY)
```

Formal-model comments on each state/vertex block are required in synthesized Python (see [output-template-agent-synthesis.md](output-template-agent-synthesis.md)).

## Orchestrator note

Skills/tools/MCP/hooks attach **inside** a DAG vertex worker, not as DAG edges ([KONVEXTRA_AGENTS.md §4](../../KONVEXTRA_AGENTS.md)).