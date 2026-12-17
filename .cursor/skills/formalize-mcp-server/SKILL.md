---
name: formalize-mcp-server
description: Rewrites MCP server markdown or mcp.json plus tool lists into a Konvextra formalization with Cap(M), allowed policy, exposure vs permission tables, and annotated client gate code. Use with /formalize-mcp-server when formalizing MCP integration, read_record/delete_record policy, or capability sets.
disable-model-invocation: true
---

# formalize-mcp-server

Transforms **MCP config** (`mcp.json`, Cursor MCP block) and/or **markdown server description** into **`<stem>-formalized.md`** beside the input.

Model: [KONVEXTRA_AGENTS.md](../../../KONVEXTRA_AGENTS.md) §8–9. References: [reference.md](reference.md), [formalize_sdk_agents/](../../../formalize_sdk_agents/).

## Invocation

```text
/formalize-mcp-server <path/to/mcp.json or server.md> [optional-output-filename.md]
```

- If given `mcp.json`, read server entries and infer or list tools (from companion docs or inline tool schemas when present).
- Default output: `<stem>-formalized.md` beside input.
- Do not commit unless the user asks.

## Workflow progress

```text
- [ ] A. Ingest mcp.json and/or markdown tool list
- [ ] B. Build Cap(M) and allowed policy A_allowed
- [ ] C. Write source mapping + exposure vs permission table
- [ ] D. HiTL — user chooses LangChain or Strands (mandatory before code)
- [ ] E. Write annotated reference (permitted_call + gated client)
- [ ] F. Write <stem>-formalized.md using output template
```

---

## Phase A — Ingest and normalize

1. **JSON:** server name, transport, command, env, any tool/resource metadata.
2. **Markdown:** documented tools (`read_record`, `delete_record`, etc.), resources, prompts, task scenarios.
3. Extract **task scope** q from user message or doc (e.g. read-only single record).

Label:

- **Advertised** — appears in Cap(M) from server/list_tools.
- **Exposed** — subset passed to model in mcp client config.
- **Invokable** — subset passing `permitted_call` for task q.

---

## Phase B — Formal MCP specification

See [mcp-model.md](../../../formalize_sdk_agents/reference/mcp-model.md).

Produce:

1. **Cap(M) = T_M ∪ R_M ∪ P_M** — table with ids and schema summaries.
2. **Allowed policy** — rules `POL-*` for `permitted(name, arguments, q, c)`.
3. **Exposure vs permission** — three-column table (discovered / exposed / client may invoke).
4. **Mermaid** — worker ↔ client ↔ gate ↔ server.

Rules:

- Discovery ≠ permission (KONVEXTRA §8).
- Model-visible tool list should be **filtered** to task needs; still gate every `call_tool`.
- Server-side authz is noted but not claimed complete in client formalization.

Use [mcp-component-map.md](../../../formalize_sdk_agents/reference/mcp-component-map.md).

---

## Phase C — Component mapping

Map each config key and doc section to Cap(M) or policy rows. Link `beforeMCPExecution` hooks to POL-* if mentioned.

---

## Phase D — Human-in-the-loop framework gate (mandatory)

**Stop before Reference implementation.**

Use **AskQuestion**:

- **Title:** Implementation framework
- **Question:** Which SDK should the annotated worker + MCP client use?
- **Options:**
  - **LangChain (Recommended)** — bind filtered tools; worker calls `permitted_call` before invoke.
  - **Strands** — Agent sees reduced tool set; worker enforces gate ([AI_AGENT_HARNESS.md §5](../../../AI_AGENT_HARNESS.md)).

Record in **Provenance**.

---

## Phase E — Annotated reference implementation

### Code style (required)

- **No nested functions**.
- **No type hints** on authored gate/client helpers.
- **CoT comments** in `permitted_call` and `gated_call_tool`.

### Core pattern (KONVEXTRA §8)

```python
ALLOWED_RECORD = "record-42"


def permitted_call(name, arguments, task_record):
    # Policy: read only, fixed record for task q.
    return (
        name == "read_record"
        and arguments == {"record_id": task_record}
        and task_record == ALLOWED_RECORD
    )


def gated_call_tool(client, name, arguments, task_record):
    # Client gate before server RPC.
    if not permitted_call(name, arguments, task_record):
        return {"status": "DENIED", "reason": "policy"}
    return client.call_tool(name, arguments)


def tools_exposed_to_model(cap_tools):
    # Exposure filter: hide delete_record from model context.
    return [t for t in cap_tools if t == "read_record"]
```

### LangChain / Strands

Show DECIDE state proposing `read_record` args; worker runs `gated_call_tool`; DENIED becomes observation in Δ.

### Policy → code map

Each POL-* row → branch in `permitted_call`.

### Non-goals

- Not full MCP SDK or transport implementation.
- Not proof of server-side enforcement.

---

## Phase F — Write output file

Follow [output-template-mcp.md](../../../formalize_sdk_agents/reference/output-template-mcp.md).

Next: `/synthesize-mcp-server <formalized.md> --framework langchain|strands` ([synthesize-mcp-server](../../synthesize-mcp-server/SKILL.md)).

Quality check:

- `delete_record` (or equivalent) explicitly denied at client for read-only task exemplars.
- Out-of-scope `read_record` ids denied.
- Cap table matches input sources or Gaps explain inference.

## Example

[sample-mcp.json](../../../formalize_sdk_agents/examples/sample-mcp.json) → [sample-mcp-formalized.md](../../../formalize_sdk_agents/examples/sample-mcp-formalized.md).

Supplementary: [sample-mcp.md](../../../formalize_sdk_agents/examples/sample-mcp.md).

Walkthrough: [MCP_CONVERT_EXAMPLE.md](../../../formalize_sdk_agents/MCP_CONVERT_EXAMPLE.md). All components: [COMPONENTS.md](../../../formalize_sdk_agents/COMPONENTS.md).

## Quick reference

| Concept | Meaning |
|---------|---------|
| Cap(M) | All tools/resources/prompts server offers |
| Exposure | What the model sees |
| permitted_call | Client gate ⊆ A_allowed |
| DENIED | Observation without server call |