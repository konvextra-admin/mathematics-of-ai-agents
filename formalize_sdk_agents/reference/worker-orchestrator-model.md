# Worker and orchestrator model (Konvextra condensed)

Source of truth: [KONVEXTRA_AGENTS.md](../../KONVEXTRA_AGENTS.md) §2 (workers), §4 (DAG orchestrators). Use when formalizing **agent assemblies** via [formalize-agent](../../.cursor/skills/formalize-agent/SKILL.md).

## Worker W (EFSM)

```text
W = (S, C, Σ, Δ, s₀, F)
```

| Symbol | Meaning |
|--------|---------|
| S | Control states (include DECIDE states explicitly) |
| C | Extended context (task inputs, observations, counters) |
| Σ | Events (TOOL_RESULT, INVOKE_SKILL_K, proposal events, failures) |
| Δ | `(s, c, e) → (s′, c′)` — **only** Δ advances control state |
| s₀ | Initial state |
| F | Terminal states (SUCCESS, FAILURE, …) |

Configuration: `zₜ = (sₜ, cₜ)`. Local retry cycles live **inside** W; do not encode them as DAG back-edges.

Sub-components attach **inside** W:

| Component | Symbol | Does not set parent s |
|-----------|--------|------------------------|
| Skill | K | Returns status to parent |
| Tool | T | Returns outcome o |
| Hook | H | Runs I when g=1; deny may stop continue |
| MCP gateway | M | Returns o or DENIED |

Deep skill-as-K reference: [efsm-model.md](efsm-model.md).

## Orchestrator G (DAG)

```text
G = (V, E)    with E ⊆ V × V acyclic
```

| Symbol | Meaning |
|--------|---------|
| V | Vertices (each maps to a worker invocation or sub-orchestrator) |
| E | Dependency edges: (u,v) means v depends on u completing |

Scheduling:

- Topological order π with ∀(u,v)∈E : π(u) < π(v)
- **Readiness:** vertices whose predecessors are **complete** (status defined per vertex contract)
- **Cycle rejection:** detect before run (e.g. `TopologicalSorter.prepare()`)

Guards (orchestration layer, not DAG edges):

- **Skip-on-failure:** if vertex u fails, dependent vertices may be skipped (document policy)
- **Concurrency:** siblings with same ready rank may run in parallel if resources allow

Components (tools, hooks, MCP, skills) are **not** DAG edges; they run inside each vertex’s **W**.

## Hybrid (macro G + micro W)

Pattern from [SKILL_CONVERT_EXAMPLE.md §6](../SKILL_CONVERT_EXAMPLE.md) (`dag-task-runner`):

1. **Macro G:** high-level phases (decompose, init, execute, summarize)
2. **EXECUTE vertex:** embeds a **second** DAG G_task over JSON tasks
3. **Each task vertex:** runs a **W** (subagent/worker) that may invoke **K**

Formalize as separate subsections in `*-agent-formalized.md`:

- `## Orchestrator specification (macro G)`
- `## Orchestrator specification (micro G)` when nested
- `## Worker specification (vertex W_name)` per vertex that has internal EFSM

## Classification signals

| Signals in source | Kind | Formalize first |
|-------------------|------|-----------------|
| Single driver loop, phased states, tool/skill calls | **worker** | W tuple + registry |
| `depends_on`, task graph JSON, topo sort, parallel ranks | **orchestrator** | G + vertex bindings |
| Both macro DAG and per-task worker traces | **hybrid** | G sections + W per vertex |

Override with `--kind worker|orchestrator|hybrid` on `/formalize-agent`.

## Agent vs component formalization

| Layer | Output | Owns |
|-------|--------|------|
| Component | `*-formalized.md` | K, T, H, Cap(M) in isolation |
| Agent | `*-agent-formalized.md` | W and/or G **wiring** + **component registry** |

Agent formalization **references** synthesized modules (`*-synthesized.py`) rather than re-defining component Δ.