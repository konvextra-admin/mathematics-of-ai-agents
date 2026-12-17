# MCP model (Konvextra condensed)

Source of truth: [KONVEXTRA_AGENTS.md](../../KONVEXTRA_AGENTS.md) Sections 8 and 9. Working reference for formalizing MCP server configs (`mcp.json`, server README, Cursor MCP integrations).

## Capability set

For MCP server **M**:

```text
Cap(M) = Tₘ ∪ Rₘ ∪ Pₘ
```

| Set | Member type | Role |
|-----|-------------|------|
| Tₘ | Tools | Callable operations → tool model **T : X × Ω → O × Ω′** ([tool-model.md](tool-model.md)) |
| Rₘ | Resources | Addressable external context **x ∈ X_ext** (read/subscribe) |
| Pₘ | Prompts | Reusable prompt templates (exposure to model, not automatic execution) |

Any set may be empty. Each capability has a stable **type + identity** (server name, tool name, URI template).

```mermaid
flowchart LR
  W[Worker] <--> C[MCP client]
  C <--> M[MCP server M]
  M --- Tm[Tools Tₘ]
  M --- Rm[Resources Rₘ]
  M --- Pm[Prompts Pₘ]
```

## Three layers (do not conflate)

| Layer | Question | Formal object |
|-------|----------|---------------|
| **Discovery** | What does the server advertise? | `Cap(M)` from `list_tools` / `list_resources` / `list_prompts` |
| **Exposure** | What does the model see in **P(s, c)**? | Subset of Cap(M) descriptions in LLM context **mₜ** |
| **Permitted call** | What may execute for task **q**? | `permitted_call(name, arguments)` ⊆ authorized actions **A_allowed(q, c)** |

KONVEXTRA §8 exemplar:

```python
def permitted_call(name, arguments):
    # Guard: task-fixed record id; not inferred from discovery alone.
  return (
    name == "read_record"
    and arguments == {"record_id": allowed_record}
  )
```

**Design rule:** `client.list_tools()` → model proposal → `permitted_call` → `client.call_tool`. Skipping the guard treats discovery as authorization.

Link to **§9** ([KONVEXTRA_AGENTS.md](../../KONVEXTRA_AGENTS.md)):

```text
A_allowed(q, c) ⊆ A
a ∈ A_allowed(q, c)   # necessary condition before execute
```

MCP server enforcement is **independent**; client-side `permitted_call` and hooks (`beforeMCPExecution`) are additional necessary checks in the formalized design.

## Resources vs tools

| Kind | Typical use | Formal note |
|------|-------------|-------------|
| Resource R ∈ Rₘ | Static or polled external content | Fetch → observation **o** into c; may not invoke full T write path |
| Tool ∈ Tₘ | Mutating or complex operations | Full **T** with Ω |

Formalize reads of resources as either dedicated **T_read_resource** or `TOOL_RESULT` from a thin adapter.

## Hooks and MCP

- `beforeMCPExecution`: enforcement hook; `g` on `(s, c, o)` with `o` = proposed MCP call → allow/deny (fail-open/closed per [hook-model.md](hook-model.md)).
- `afterMCPExecution`: audit or `additional_context`; does not replace Δ.

## Worker integration

```text
proposal aₜ from πθ
if permitted_call(aₜ) ∧ authorize(aₜ, q, c):
    (oₜ, ωₜ₊₁) = T_MCP(aₜ, ωₜ)
    Δ(sₜ, cₜ, TOOL_RESULT[oₜ])
else:
    Δ(sₜ, cₜ, TOOL_FAIL[DENIED])
```

## Formalization outputs

When documenting server **M**, always include:

1. **Cap(M)** inventory (tables for Tₘ, Rₘ, Pₘ)
2. Task-scoped **A_allowed** / `permitted_call` policy
3. Exposure policy (which capabilities appear in model context)
4. Trust boundaries (server-side auth vs client policy vs hooks)