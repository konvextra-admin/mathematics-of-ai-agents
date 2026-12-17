# Formalized tool: read_workspace

## Provenance

| Field | Value |
|-------|--------|
| Source | `formalize_sdk_agents/examples/naive-research-agent/tools/read_workspace.py` |
| Formalized | `formalize_sdk_agents/examples/naive-research-agent/tools/read_workspace-formalized.md` |
| Date | 2025-12-17 |
| Model reference | [KONVEXTRA_AGENTS.md](../../../../KONVEXTRA_AGENTS.md) §5; [tool-model.md](../../../reference/tool-model.md) |

## Informal summary

Read UTF-8 text from one or more workspace-relative paths. Returns structured snippets or per-path errors. Read-only with respect to worker control state.

## Tool specification

### Signature

```text
T_read : X × Ω → O
```

### Input domain X

| Field | Required | Description |
|-------|----------|-------------|
| paths | yes | List of paths (relative to `workspace_root` in env or cwd) |

### Outcome domain O

| Variant | Fields | When |
|---------|--------|------|
| success | ok=true, snippets[], errors=[] | At least one file read and no errors |
| failure | ok=false, snippets[], errors[] | All paths failed or empty paths |

### Environment Ω

| Store | Read | Write | Notes |
|-------|------|-------|-------|
| filesystem | yes | no | UTF-8 decode |

### Outcome vs Δ (boundary)

Worker state `READ_NOTES` calls `tool_core`; **Δ** maps `ok` to `DRAFT` or `FAILURE`. Tool does not assign `state`.

```mermaid
flowchart LR
  W[Worker_READ_NOTES] --> T[tool_core]
  T --> O[outcome_dict]
  O --> Delta[Delta_transition]
```

## Component mapping

| Source | Formal role |
|--------|-------------|
| tool_core(x, env) | **T** implementation |
| return dict | **O** only |
| OSError handling | errors[] in **O** |

## Gaps

- No path allowlist; worker should call **A_allowed** before invoke (§9).
- Partial success (some paths fail) treated as failure; document if relaxed.

## Next step

`/synthesize-tool tools/read_workspace-formalized.md --framework langchain`