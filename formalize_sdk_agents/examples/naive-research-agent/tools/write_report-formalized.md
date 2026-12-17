# Formalized tool: write_report

## Provenance

| Field | Value |
|-------|--------|
| Source | `formalize_sdk_agents/examples/naive-research-agent/tools/write_report.py` |
| Formalized | `formalize_sdk_agents/examples/naive-research-agent/tools/write_report-formalized.md` |
| Date | 2025-12-17 |
| Model reference | [KONVEXTRA_AGENTS.md](../../../../KONVEXTRA_AGENTS.md) §5; [tool-model.md](../../../reference/tool-model.md) |

## Informal summary

Write markdown report body to a filesystem path, creating parent directories when needed. Returns byte count on success; does not mutate worker control state.

## Tool specification

### Signature

```text
T_write : X × Ω → O × Ω′
```

### Input domain X

| Field | Required | Description |
|-------|----------|-------------|
| path | yes | Destination path relative to workspace_root |
| body | yes | UTF-8 markdown string |

### Outcome domain O

| Variant | Fields | When |
|---------|--------|------|
| success | ok=true, path, bytes_written | Write completed |
| failure | ok=false, path, bytes_written=0, error | OSError |

### Environment Ω

| Store | Read | Write | Notes |
|-------|------|-------|-------|
| filesystem | no | yes | may create parent dirs |

### Outcome vs Δ (boundary)

State `WRITE_REPORT` invokes **T_write**; **Δ** moves to `CRITIQUE` or `FAILURE`.

## Component mapping

| Source | Formal role |
|--------|-------------|
| tool_core | **T** |
| makedirs + open wb | ω′ update |
| no state variable in tool | boundary preserved |

## Gaps

- No sandbox: any path under workspace_root writable; restrict in **A_allowed**.

## Next step

`/synthesize-tool tools/write_report-formalized.md --framework langchain`