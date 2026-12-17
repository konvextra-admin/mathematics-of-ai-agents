# Output template: `<stem>-formalized.md` (hooks)

Copy this outline when formalizing a **hooks.json** configuration and its scripts. Replace placeholders; keep section headings stable.

---

```markdown
# Formalized hook set: {{HOOK_SET_NAME}}

## Provenance

| Field | Value |
|-------|--------|
| Source | `{{SOURCE_PATH}}` (e.g. `.cursor/hooks.json`, `.cursor/hooks/*`) |
| Formalized | `{{OUTPUT_PATH}}` |
| Date | {{ISO_DATE}} |
| Scope | {{project \| user}} hooks |
| Model reference | [KONVEXTRA_AGENTS.md]({{REL_PATH_TO_KONVEXTRA}}) §6; [hook-model.md]({{REL_PATH_TO_HOOK_MODEL}}) |

## Informal summary

{{2–4 sentences: what events are intercepted, safety/audit goal, fail-open vs fail-closed stance.}}

## Hook specification

### Per-hook entries

For each array element under each event in `hooks.json`:

| Hook id | Event e | Matcher | failClosed | timeout | Type | Script |
|---------|---------|---------|------------|---------|------|--------|
| ... | ... | ... | ... | ... | command \| prompt | path |

### Guard inventory

| Guard id | Predicate g(s, c, o) | Reads (s, c, o fields) |
|----------|------------------------|-------------------------|
| ... | ... | ... |

### Intervention inventory

| Hook id | When g=1 | I (effect) | Host output fields |
|---------|----------|------------|----------------------|
| ... | ... | allow/deny/ask, audit, inject context, follow-up | permission, additional_context, ... |

### Event diagram

```mermaid
flowchart LR
  E[Event e] --> G{g?}
  G -->|1| I[Intervention]
  G -->|0| N[Skip]
  I --> CONT[Continue host / Δ]
  N --> CONT
```

### Fail policy

| Hook id | On crash / timeout / invalid JSON | Rationale |
|---------|-----------------------------------|-----------|
| ... | fail-open \| fail-closed | ... |

## Hook component mapping

| Source (hooks.json / script) | Formal role (e, g, I) | Notes |
|------------------------------|------------------------|-------|
| ... | ... | ... |

## Relationship to worker Δ

{{Explicit statement: hooks do not choose sₜ₊₁; list any script lines that violate this.}}

## Authorization (§9)

| Enforcement event | Maps to A_allowed check |
|-------------------|-------------------------|
| ... | ... |

## Gaps and instruction-only risks

- {{bullet list}}

## Reference implementation (optional driver sketch)

### Architecture

{{Scripts implement I; test g in isolation; outer worker owns Δ.}}

### Module: `{{suggested_filename}}.py`

```python
# Annotated reference — predicate tests only; not a hook runtime.


def should_act(event, state, context, observation):
    # Step 1: match event id.
    # Step 2: evaluate trusted fields only.
    # Step 3: return 0/1 eligibility for I.
  ...


def intervention(event, state, context, observation):
    # Step 1: if not should_act: no-op.
    # Step 2: perform audit / return permission JSON shape (documented).
  ...
```

### Guard → code map

| Guard id | Code location |
|----------|---------------|
| ... | `should_act` branch / script line |

### Non-goals

- Replacing Cursor hook runtime
- Owning worker control states inside hook scripts
- ...

## Suggested next steps

1. {{Unit tests for each g with pass/fail/unrelated events}}
2. {{Document failClosed for safety-critical gates}}
3. {{Align beforeMCPExecution / beforeShellExecution with A_allowed}}
```

---

## File naming

- Default: beside hooks config, `<stem>-formalized.md` (e.g. `hooks-formalized.md`)
- Optional: user-provided output path