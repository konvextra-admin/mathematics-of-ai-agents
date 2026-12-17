# MCP config (mcp.json / README) → formal component map

Use this table when building the **MCP component mapping** section of `*-formalized.md` (MCP servers). Map config and docs to **Cap(M)**, exposure, and **A_allowed** policy.

## mcp.json (Cursor / project)

| Config field | Formal component | Formalization notes |
|--------------|------------------|---------------------|
| Server key / name | Server id **M** | Prefix for tool ids `M.tool_name` |
| `command` / `url` / transport | Attachment to **Ω** | How client reaches server; not Cap(M) itself |
| `env` / `headers` | Credentials slice of **ω** | Trust boundary; never in LLM **mₜ** |
| `args` | Server startup **X** | Runtime only |
| Disabled / commented server | Cap(M) = ∅ for that M | Note in provenance |

Discovery yields **Cap(M)** at runtime; formalization may cite static README/tool list when discovery output is unavailable.

## README / server documentation

| Doc section | Formal component | Notes |
|-------------|------------------|--------|
| Tool list | **Tₘ** | Table: name, **X**, **O**, Ω effects |
| Resources | **Rₘ** | URI patterns, MIME, mutability |
| Prompts | **Pₘ** | Template names; args if any |
| Authentication | Server-side **A_allowed** | Complement client `permitted_call` |
| Rate limits / quotas | Constraints on **T** | Bounds in gaps or context |
| Examples | Traces | Check against §9 policy |

## Client integration files

| Artifact | Maps to |
|----------|---------|
| `mcpDetails` / server instructions in agent config | Exposure subset of Cap(M) |
| Hook `beforeMCPExecution` matcher | **g** on MCP proposals ([hook-component-map.md](hook-component-map.md)) |
| Allowlist in worker code | `permitted_call` / **A_allowed** |

## Capability table template (per server M)

| Id | Kind | ∈ set | Input **X** (summary) | Outcome **O** (summary) | ω effect |
|----|------|-------|------------------------|-------------------------|----------|
| `read_record` | tool | Tₘ | `record_id` | record or error | read DB |
| `docs/{id}` | resource | Rₘ | uri | content | read |
| `summarize_tpl` | prompt | Pₘ | vars | N/A (template) | none |

## Three-layer checklist

| Layer | Question to answer in formalized doc |
|-------|--------------------------------------|
| Discovery | Full **Cap(M)** = Tₘ ∪ Rₘ ∪ Pₘ |
| Exposure | Which rows appear in model tool/resource lists |
| Permitted call | For task **q**, which (name, args) ∈ **A_allowed(q, c)** |

## Policy naming convention

| Construct | Example |
|-----------|---------|
| Task scope constant | `allowed_record`, `allowed_paths` |
| Predicate | `permitted_call(name, arguments)` |
| Hook guard | `should_allow_mcp(event, s, c, o)` |

## Common gaps

| Signal in config/docs | Classification |
|-----------------------|----------------|
| All tools advertised to model | Over-exposure risk |
| No client allowlist for destructive tools | §9 gap |
| Resource URIs with secrets | Leak risk in **mₜ** |
| Prompt-only server (Pₘ only) | No **T** until invoked via host |

Link full authorization story to [mcp-model.md](mcp-model.md) and [KONVEXTRA_AGENTS.md](../../KONVEXTRA_AGENTS.md) §9.