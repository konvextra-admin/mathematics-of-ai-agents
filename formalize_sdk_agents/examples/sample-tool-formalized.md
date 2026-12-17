# Formalized tool: read_document

## Provenance

| Field | Value |
|-------|--------|
| Source | `formalize_sdk_agents/examples/sample_read_document_tool.py` |
| Formalized | `formalize_sdk_agents/examples/sample-tool-formalized.md` |
| Date | 2025-12-17 |
| Implementation framework | LangChain (exemplar StructuredTool wrapper) |
| Model reference | [KONVEXTRA_AGENTS.md](../../KONVEXTRA_AGENTS.md) §5 |

## Informal summary

Read UTF-8 text from a filesystem path. Returns a structured outcome `{ok, text}`; does not mutate worker control state or context in place.

## Tool specification

```text
T_read : X × Ω → O × Ω′
```

| Symbol | Meaning |
|--------|---------|
| **X** | `path` (str) |
| **O** | `{ok: bool, text: str \| None}` |
| **Ω** | filesystem; read-only for this tool (ω′ = ω on success) |

## Worker integration

| Worker step | Event | Use of **o** |
|-------------|-------|--------------|
| EXECUTE_READ | TOOL_RESULT | if o.ok: c.text := o.text → VALIDATE; else → FAILURE |

## Component mapping

| Source | Formal role |
|--------|-------------|
| read_document(path) | **T** implementation |
| return dict | **O**; no `state =` inside tool |
| OSError branch | ok=false distinguishable from success |

## Gaps

- No path authorization; separate **A_allowed** check before call (§9).

## Reference implementation

Worker branch after tool call (see KONVEXTRA §5 good example):

```python
outcome = read_document(path)
if outcome["ok"]:
    c["text"] = outcome["text"]
    state = "SUMMARIZE"
else:
    state = "FAILURE"
```

LangChain wrapper binds **T** only; worker still owns **Δ**.