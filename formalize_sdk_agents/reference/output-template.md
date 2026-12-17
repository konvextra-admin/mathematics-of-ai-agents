# Output template: `<stem>-formalized.md`

Copy this outline when writing the formalized file. Replace placeholders; keep section headings stable for consistency.

---

```markdown
# Formalized skill: {{SKILL_NAME}}

## Provenance

| Field | Value |
|-------|--------|
| Source | `{{SOURCE_PATH}}` |
| Formalized | `{{OUTPUT_PATH}}` |
| Date | {{ISO_DATE}} |
| Implementation framework | {{LangChain \| Strands}} (user-selected via HiTL) |
| Model reference | [KONVEXTRA_AGENTS.md]({{REL_PATH_TO_KONVEXTRA}}) |

## Informal summary

{{2–4 sentences: what the skill does, who invokes it, main success criterion.}}

If the skill is an iterative refine procedure, note whether it implements a full **W_G** loop or one leg only (PLAN, IMPLEMENT, or EVALUATE). See [goal-directed-efsm.md](goal-directed-efsm.md).

## EFSM specification

### Tuple

```text
K = (Sₖ, Cₖ, Σₖ, Δₖ, sₖ₀, Fₖ)
```

- **Sₖ:** {{comma-separated state ids}}
- **Cₖ:** {{context schema prose}}
- **Σₖ:** {{event ids}}
- **sₖ₀:** `{{INITIAL}}`
- **Fₖ:** `{{TERMINALS}}`

### State inventory

| State | Intent | Context read | Context write | Admissible events |
|-------|--------|--------------|---------------|-------------------|
| ... | ... | ... | ... | ... |

### Transition table

| From | Event / guard | Context update | To |
|------|---------------|----------------|-----|
| ... | ... | ... | ... |

### Context model (worker / external / LLM)

| Field | Worker | External | In LLM context P(s,c) |
|-------|--------|----------|-------------------------|
| ... | ... | ... | ... |

### State diagram

```mermaid
flowchart LR
  ...
```

## Skill component mapping

| Source section (input skill) | EFSM role | Notes |
|------------------------------|-----------|--------|
| ... | ... | ... |

## Gaps and instruction-only risks

- {{bullet list}}

## Reference implementation ({{framework}})

### Architecture

{{Outer EFSM driver owns Δ; LLM only in DECIDE states.}}

### Module: `{{suggested_filename}}.py`

```python
# Annotated reference — not a production runtime.
...
```

### Transition → code map

| Transition row id | Code location |
|-------------------|---------------|
| ... | `function_name` / line comment tag |

### Non-goals

- Full Konvextra runtime or execution engine
- Autonomous tool registration without guards
- ...

## Suggested next steps

1. {{Regression tests for guards}}
2. {{Bounded retries / timeouts}}
3. {{Hook predicate tests if applicable}}
```

---

## File naming

- Default: same directory as input, `<original-stem>-formalized.md`
- Optional user override: second argument to `/formalize-skill`