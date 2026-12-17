# Output template: `<stem>-formalized.md` (MCP)

Copy this outline when formalizing an **MCP server** integration (`mcp.json`, server README, client policy). Replace placeholders; keep section headings stable.

---

```markdown
# Formalized MCP server: {{SERVER_NAME}}

## Provenance

| Field | Value |
|-------|--------|
| Source | `{{SOURCE_PATH}}` |
| Formalized | `{{OUTPUT_PATH}}` |
| Date | {{ISO_DATE}} |
| Model reference | [KONVEXTRA_AGENTS.md]({{REL_PATH_TO_KONVEXTRA}}) §8–9; [mcp-model.md]({{REL_PATH_TO_MCP_MODEL}}) |

## Informal summary

{{2–4 sentences: what M provides, typical worker tasks, trust boundaries.}}

## Capability specification

### Set

```text
Cap(M) = Tₘ ∪ Rₘ ∪ Pₘ
```

### Tools Tₘ

| Tool id | X (summary) | O (summary) | Ω effect |
|---------|-------------|-------------|----------|
| ... | ... | ... | ... |

### Resources Rₘ

| Resource id / URI pattern | Content | ω effect |
|----------------------------|---------|----------|
| ... | ... | read |

### Prompts Pₘ

| Prompt id | Purpose | Exposed to model? |
|-----------|---------|-------------------|
| ... | ... | yes \| no |

## Three-layer policy

| Layer | This deployment |
|-------|-----------------|
| Discovery | {{how Cap(M) is obtained}} |
| Exposure | {{subset in P(s,c) / tool list}} |
| Permitted call | {{permitted_call / A_allowed}} |

### permitted_call / A_allowed

| Task q | Allowed (name, arguments) | Denied examples |
|--------|----------------------------|-----------------|
| ... | ... | ... |

### Diagram

```mermaid
flowchart LR
  D[Discovery Cap(M)] --> E[Exposure to model]
  E --> P[Proposal a]
  P --> B{permitted_call ∧ §9?}
  B -->|Yes| T[MCP tool T]
  B -->|No| DEN[DENIED]
  T --> O[Observation]
  O --> W[Worker Δ]
```

## MCP component mapping

| Source (mcp.json / README / hooks) | Formal role | Notes |
|------------------------------------|-------------|-------|
| ... | Tₘ, Rₘ, Pₘ, policy | ... |

## Hooks

| Event | Matcher | Guard / enforcement |
|-------|---------|---------------------|
| beforeMCPExecution | ... | ... |

## Gaps and instruction-only risks

- {{bullet list}}

## Reference implementation

### Architecture

{{Client lists Cap(M); worker enforces permitted_call; hooks at beforeMCPExecution optional.}}

### Module: `{{suggested_filename}}.py`

```python
# Annotated reference — not an MCP SDK.


def permitted_call(name, arguments, allowed_actions):
    # Step 1: compare proposal to task-scoped allow set.
    # Step 2: return allow/deny; discovery alone must not imply True.
  ...


def call_mcp_tool(client, proposal, allowed_actions, omega):
    # Step 1: deny if not permitted_call.
    # Step 2: invoke tool; return (o, omega_prime) for Δ.
  ...


def worker_mcp_step(state, context, proposal, q):
    # Step 1: authorize proposal against A_allowed(q, context).
    # Step 2: call_mcp_tool or TOOL_FAIL.
  ...
```

### Capability → code map

| Cap(M) member | Adapter / check location |
|---------------|---------------------------|
| ... | ... |

### Non-goals

- Equating list_tools with authorization
- Server-only security without client policy
- ...

## Suggested next steps

1. {{Table-driven tests for permitted_call}}
2. {{Shrink exposure for destructive Tₘ}}
3. {{failClosed hooks on beforeMCPExecution for production}}
```

---

## File naming

- Default: beside config or README, `<server-stem>-formalized.md`
- Optional: user-provided output path