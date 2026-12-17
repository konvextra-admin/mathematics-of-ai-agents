# Output template: `<stem>-formalized.md` (tools)

Copy this outline when formalizing a **tool** (Python module, SDK tool, or markdown spec). Replace placeholders; keep section headings stable.

---

```markdown
# Formalized tool: {{TOOL_NAME}}

## Provenance

| Field | Value |
|-------|--------|
| Source | `{{SOURCE_PATH}}` |
| Formalized | `{{OUTPUT_PATH}}` |
| Date | {{ISO_DATE}} |
| Model reference | [KONVEXTRA_AGENTS.md]({{REL_PATH_TO_KONVEXTRA}}) §5; [tool-model.md]({{REL_PATH_TO_TOOL_MODEL}}) |

## Informal summary

{{2–4 sentences: what external effect the tool has, success criterion on O, read-only vs mutating.}}

## Tool specification

### Signature

```text
T : X → O          # or T : X × Ω → O × Ω′ if environment changes
```

### Input domain X

| Field | Required | Description |
|-------|----------|-------------|
| ... | ... | ... |

### Outcome domain O

| Variant | Fields | When |
|---------|--------|------|
| success | ... | ... |
| failure | ... | ... |

### Environment Ω

| Store | Read | Write | Notes |
|-------|------|-------|-------|
| ... | ... | ... | ... |

### Outcome vs Δ (boundary)

{{Tool returns O and updates ω only; worker maps O to events and applies Δ.}}

```mermaid
flowchart LR
  X[x] --> T[T]
  W[Ω] --> T
  T --> O[o]
  T --> W2[Ω′]
  O --> E[TOOL_RESULT / TOOL_FAIL]
  E --> D[Worker Δ]
```

## Tool component mapping

| Source section / symbol | Formal role | Notes |
|-------------------------|-------------|-------|
| ... | X, O, Ω | ... |

## Authorization (§9)

| Argument / target | In A_allowed for task q? |
|-------------------|--------------------------|
| ... | trusted policy prose |

## Gaps and instruction-only risks

- {{bullet list}}

## Reference implementation

### Architecture

{{Pure T; worker driver calls T then Δ.}}

### Module: `{{suggested_filename}}.py`

```python
# Annotated reference — not a production runtime.


class {{OutcomeName}}:
  def __init__(self, ok, payload=None, error=None):
    # Step 1: hold outcome fields only; no worker state.
    self.ok = ok
    self.payload = payload
    self.error = error


def {{tool_fn}}(x, omega):
    # Step 1: perform external operation using x.
    # Step 2: return Outcome; do not set control state.
  ...


def worker_step(state, context, x_allowed):
    # Step 1: check authorization outside T.
    # Step 2: call T, then Δ on result.
  ...
```

### Outcome → code map

| O variant | Code location |
|-----------|---------------|
| ... | `{{tool_fn}}` return branch |

### Non-goals

- Embedding control-flow or context["state"] in T
- Autonomous inner-agent tool registration without guards
- ...

## Suggested next steps

1. {{Contract tests for X → O}}
2. {{Model Ω writes for destructive tools}}
3. {{Hook or gate at worker for §9}}
```

---

## File naming

- Default: beside source, `<original-stem>-formalized.md`
- Optional: user-provided output path