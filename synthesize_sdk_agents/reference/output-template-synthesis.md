# Output template: `<stem>-synthesis.md`

```markdown
# Synthesis manifest: {{COMPONENT_NAME}}

## Provenance

| Field | Value |
|-------|--------|
| Formalized source | `{{FORMALIZED_PATH}}` |
| Framework | {{langchain \| strands}} |
| Synthesized module | `{{PY_PATH}}` |
| Date | {{ISO_DATE}} |

## Ingress

| Entrypoint | When caller invokes | Arguments |
|------------|---------------------|-----------|
| ... | ... | ... |

## Egress

| Return | Meaning for parent worker W |
|--------|------------------------------|
| ... | ... |

## Dependencies

- Python packages: ...
- Environment: OPENAI_API_KEY, OPENAI_MODEL (if DECIDE states present)

## Wiring example

```python
# Parent worker W — 5–15 lines showing call into synthesized module.
...
```

## Ingress/egress map

| Manifest row | Function in `-synthesized.py` |
|--------------|-------------------------------|
| ... | ... |

## Non-goals

- Not a full Konvextra runtime
- Server-side MCP auth not replaced by client gate alone
```