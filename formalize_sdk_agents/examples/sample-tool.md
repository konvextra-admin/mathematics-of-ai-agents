# Tool: read_document

Read UTF-8 text from a single file path authorized for the current task.

## Inputs (X)

| Field | Type | Required |
|-------|------|----------|
| path | string filesystem path | yes |

## Output (O)

| Case | Fields |
|------|--------|
| success | `ok: true`, `text: string` (may be empty) |
| failure | `ok: false`, `text: null` |

## Side effects

Read-only; environment unchanged.

## Errors

Filesystem errors map to `ok: false`, not raised to worker.

## Worker note

Worker must check path against `allowed_path` before calling; tool does not enforce ACL.