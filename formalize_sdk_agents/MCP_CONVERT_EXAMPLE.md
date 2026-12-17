# MCP conversion example: server config → Konvextra formalization → gated client

This document shows how an **MCP server** description (`mcp.json`, README, or tool inventory) becomes a **formalized markdown** specification for **Cap(M)** and **client policy**, and how that relates to Cursor **`beforeMCPExecution`** hooks. Mirrors [SKILL_CONVERT_EXAMPLE.md](SKILL_CONVERT_EXAMPLE.md).

Theory: [KONVEXTRA_AGENTS.md §8–9](../KONVEXTRA_AGENTS.md). Hook gate walkthrough: [HOOK_CONVERT_EXAMPLE.md §6](HOOK_CONVERT_EXAMPLE.md#6-exemplar-b-beforemcpexecution-mcp-gate).

---

## 1. Introduction

The [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) lets hosts discover **tools**, **resources**, and **prompts** from external servers. Konvextra models a server **M** by its capability set:

```text
Cap(M) = Tₘ ∪ Rₘ ∪ Pₘ
```

Advertising a capability is not the same as **authorizing** a call for the current task. The project skill **`formalize-mcp-server`** ([SKILL.md](../.cursor/skills/formalize-mcp-server/SKILL.md)) bridges server metadata and a policy-aware client sketch. Output: **`<stem>-formalized.md`** ([output-template-mcp.md](reference/output-template-mcp.md)).

---

## 2. Public MCP landscape (brief)

| Area | Examples | Notes for formalization |
|------|----------|-------------------------|
| Protocol spec | [modelcontextprotocol.io](https://modelcontextprotocol.io/) | Transport, `tools/list`, `tools/call` |
| Reference servers | [github.com/modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers) | Postgres, filesystem, fetch—each yields different **Cap(M)** |
| IDE integration | Cursor MCP settings, `mcp.json` | Discovery in UI ≠ task-bound **A_allowed** |
| Auth | OAuth, API keys per server | Server-side enforcement required; client policy still needed |
| Community lists | Awesome MCP indexes | Same rule: list tools → filter → permit |

This repo does **not** mirror full SDK specs or vendored server configs. Samples stay hypothetical ([examples/sample-mcp.md](examples/sample-mcp.md)).

---

## 3. Conversion pipeline (three layers)

```mermaid
flowchart LR
  subgraph layer1 [Config_layer]
    McpJson["mcp.json_or_README"]
  end
  subgraph layer2 [Formal_layer]
    Formalize["formalize-mcp-server"]
    FormalMd["db-mcp-formalized.md"]
  end
  subgraph layer3 [Executable_layer]
    Cap["Cap_M_inventory"]
    Policy["permitted_call"]
    Client["call_tool"]
    Delta["worker_delta"]
  end
  McpJson --> Formalize --> FormalMd
  FormalMd --> Cap
  FormalMd --> Policy
  Policy --> Client --> Delta
```

| Layer | Artifact | What it gives you |
|-------|----------|-------------------|
| 1 — Config | Server manifest + docs | Advertised **Tₘ**, **Rₘ**, **Pₘ** |
| 2 — Formal | `*-formalized.md` | Exposure vs allowed sets, **P(s,c)** for DECIDE, gaps |
| 3 — Executable | Filtered client | `list_tools` → task filter → `permitted_call` → `call_tool` |

---

## 4. Applying formalize-mcp-server

```text
/formalize-mcp-server path/to/mcp.json
/formalize-mcp-server path/to/server-README.md
```

| Step | Agent action |
|------|----------------|
| A | Ingest server id, transport, tool/resource/prompt list |
| B | Formal **Cap(M)**; trusted task scope **q** |
| C | MCP component mapping ([mcp-component-map.md](reference/mcp-component-map.md)) |
| D | **Mandatory HiTL** when DECIDE states propose MCP calls |
| E–F | Write **`<stem>-formalized.md`** beside input |

---

## 5. Exemplar: discovery vs permission (KONVEXTRA §8)

Hypothetical database server **M** exposes `read_record` and `delete_record`. Task **q**: read `record-42` only.

### Bad example — discovered tools forwarded blindly

```python
tools = client.list_tools()
request = ask_model(question, tools)
result = client.call_tool(request.name, request.arguments)
```

The model may choose `delete_record` or another record id. The server might reject the call, but the client has not established task scope.

### Good example — explicit permission function

```python
allowed_record = "record-42"


def permitted_call(name, arguments):
    return (
        name == "read_record"
        and arguments == {"record_id": allowed_record}
    )


exposed_to_model = ["read_record"]
request = ask_model(question, exposed_to_model)
if permitted_call(request.name, request.arguments):
    result = client.call_tool(request.name, request.arguments)
else:
    result = "DENIED"
```

| Concept | Set / function |
|---------|----------------|
| **Cap(M)** | `{read_record, delete_record}` (discovered) |
| **Exposed to model** | `{read_record}` ⊆ **Tₘ** (policy choice) |
| **Permitted invoke** | `permitted_call` ⊆ exposed × args (**A_allowed** for MCP) |
| **Worker **Δ**** | Branch on observation vs `DENIED` → SUCCESS path or FAILURE |

```mermaid
flowchart LR
  List[list_tools_Cap_M] --> Filter[exposed_to_model]
  Filter --> Decide[LLM_DECIDE_proposal]
  Decide --> Perm{permitted_call?}
  Perm -->|Yes| Call[call_tool]
  Perm -->|No| Den[DENIED]
  Call --> Obs[observation_in_c]
  Den --> Obs
  Obs --> Delta[Delta_W]
```

**Why this is better:** Discovery, exposure, and permission are three different sets ([KONVEXTRA §8](../KONVEXTRA_AGENTS.md)). Link to §9: proposals must satisfy `a ∈ A_allowed(q,c)`.

### Formalization sketch (subset)

| Field | Value |
|-------|--------|
| **M** | `hypothetical-db-mcp` |
| **Tₘ** | `read_record`, `delete_record` |
| **Task scope** | `allowed_record = record-42`, read-only |
| **Exposure policy** | Hide `delete_record` from **P(s,c)** at PLAN |
| **Invoke policy** | `permitted_call` as above |
| **Terminal evidence** | Observation contains record payload; not merely model text |

---

## 6. Cursor `beforeMCPExecution` + client policy

Cursor runs hooks **before** an MCP tool executes in the agent. That is an **editor enforcement point**; your worker still needs **`permitted_call`** when the same server is used outside Cursor.

| Mechanism | Role |
|-----------|------|
| `beforeMCPExecution` hook | Hook **H**: `g` on proposed MCP call; **I** returns `permission: deny` |
| `permitted_call` in worker | Same task scope in application **Δ** dispatch |
| MCP server ACL | Independent enforcement (necessary, not sufficient) |

See [HOOK_CONVERT_EXAMPLE.md §6](HOOK_CONVERT_EXAMPLE.md#6-exemplar-b-beforemcpexecution-mcp-gate) for a deny-delete hook formalization.

```mermaid
flowchart TB
  subgraph cursor [Cursor_agent]
    Hook[beforeMCPExecution]
  end
  subgraph worker [Custom_worker_W]
    Policy[permitted_call]
    Call[call_tool]
  end
  Proposal[MCP_proposal] --> Hook
  Hook -->|allow| Policy
  Hook -->|deny| Denied[DENIED]
  Policy --> Call
  Policy --> Denied
```

**Consistency rule:** Document the same read-only scope in hook formalization and MCP formalization files to avoid divergent behavior.

---

## 7. Embedding MCP in worker **Δ**

```python
def delta_plan_mcp(state, context, proposal, permitted_call):
    # DECIDE consumed; authorize before side effect.
    if state == "PLAN" and permitted_call(proposal.name, proposal.arguments):
        context["pending_mcp"] = proposal
        return "CALL_MCP", context
    return "FAILURE", context


def delta_call_mcp(state, context, client, permitted_call):
    if state != "CALL_MCP":
        return state, context
    pending = context["pending_mcp"]
    if not permitted_call(pending.name, pending.arguments):
        return "FAILURE", context
    result = client.call_tool(pending.name, pending.arguments)
    context["mcp_result"] = result
    return "PROCESS_RESULT", context
```

LangChain / Strands: use structured output for **proposal** at **PLAN** only; never register the MCP client as an autonomous tool on the inner agent ([AI_AGENT_HARNESS.md §5](../AI_AGENT_HARNESS.md)).

Optional sub-skill **K** (e.g. verify DB row matches expectation) runs after **PROCESS_RESULT**—see [SKILL_CONVERT_EXAMPLE.md](SKILL_CONVERT_EXAMPLE.md).

---

## 8. MCP component mapping (subset)

| Source | Formal field |
|--------|--------------|
| `mcp.json` server name | **M** id |
| `command` / `url` | Transport (out of **Cap(M)** but affects deployment) |
| README tool table | **Tₘ** entries with argument shapes |
| Resource URIs | **Rₘ** |
| Prompt templates | **Pₘ** |
| “Read-only task” prose | **A_allowed** / `permitted_call` |
| Env secrets | Deployment gap—not executable permission |

---

## 9. MCP vs tool vs hook

| Situation | Use |
|-----------|-----|
| Single in-process Python function | formalize-**tool** |
| Remote server with multiple capabilities | formalize-**mcp** |
| Editor-only gate on MCP calls | formalize-**hook** (+ link MCP policy) |
| Multi-step workflow using MCP results | formalize-**skill** for **K**, MCP for **M** |

---

## 10. From formalized markdown to production

| Step | Action |
|------|--------|
| 1 | Test `permitted_call` rejects `delete_record` and wrong ids |
| 2 | Test model never receives `delete_record` in exposure set when read-only |
| 3 | Align `beforeMCPExecution` hook guards with `permitted_call` |
| 4 | Verify server-side auth independently |
| 5 | Regression: structured proposal alone does not prove read happened ([AI_AGENT_HARNESS.md §6](../AI_AGENT_HARNESS.md)) |

---

## 11. Further reading

| Document | Use |
|----------|-----|
| [KONVEXTRA_AGENTS.md §8](../KONVEXTRA_AGENTS.md) | Cap(M), discovery vs permission |
| [KONVEXTRA_AGENTS.md §9](../KONVEXTRA_AGENTS.md) | **A_allowed** |
| [COMPONENTS.md](COMPONENTS.md) | Worker composition diagram |
| [HOOK_CONVERT_EXAMPLE.md](HOOK_CONVERT_EXAMPLE.md) | `beforeMCPExecution` |
| [TOOL_CONVERT_EXAMPLE.md](TOOL_CONVERT_EXAMPLE.md) | Pure **T** vs **Δ** (local tools) |
| [reference/mcp-model.md](reference/mcp-model.md) | Formal symbols |
| [reference/mcp-component-map.md](reference/mcp-component-map.md) | Config → formal |
| [.cursor/skills/formalize-mcp-server/SKILL.md](../.cursor/skills/formalize-mcp-server/SKILL.md) | Workflow |

```text
/formalize-mcp-server path/to/sample-mcp.md
```

Implement **Cap(M)**, exposure filter, and `permitted_call` before any `call_tool`.