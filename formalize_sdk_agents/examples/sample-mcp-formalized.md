# Formalized MCP: example-db

## Provenance

| Field | Value |
|-------|--------|
| Source | `formalize_sdk_agents/examples/sample-mcp.md` |
| Formalized | `formalize_sdk_agents/examples/sample-mcp-formalized.md` |
| Date | 2025-12-17 |
| Implementation framework | Plain Python client gate |
| Model reference | [KONVEXTRA_AGENTS.md](../../KONVEXTRA_AGENTS.md) §8–9 |

## Informal summary

Server **M** advertises read and delete tools. Task policy allows only `read_record` with `record_id=record-42`. Client enforces **permitted_call** before `call_tool`; model exposure may list only `read_record`.

## Server specification

```text
Cap(M) = T_m ∪ R_m ∪ P_m
```

| Set | Members |
|-----|---------|
| T_m | read_record, delete_record |
| R_m | (empty in sample) |
| P_m | (empty in sample) |

### Policy

```text
allowed_record = "record-42"
permitted_call(name, args) =
  name = "read_record" ∧ args = {"record_id": allowed_record}
```

### Discovery vs permission

| Stage | What happens |
|-------|----------------|
| list_tools | Cap(M) discovered |
| P(s,c) for DECIDE | Expose only read_record to model |
| call_tool | permitted_call gate; else DENIED |

## Component mapping

| Source section | Formal role |
|----------------|-------------|
| Capabilities table | **T_m** |
| Task scope | **A_allowed** binding |
| mcp.json snippet | server launch, not authorization |

## Gaps

- Server must still enforce auth independently; client gate is not full security architecture.

## Reference implementation

```python
ALLOWED_RECORD = "record-42"


def permitted_call(name, arguments):
    return (
        name == "read_record"
        and arguments == {"record_id": ALLOWED_RECORD}
    )


def dispatch_mcp(client, request):
    if permitted_call(request.name, request.arguments):
        return client.call_tool(request.name, request.arguments)
    return "DENIED"
```

Pair with formalized **beforeMCPExecution** hook for Cursor (see [HOOK_CONVERT_EXAMPLE.md](../HOOK_CONVERT_EXAMPLE.md)).