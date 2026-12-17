# Output template: `<stem>-agent-formalized.md`

Stable section order for [formalize-agent](../../.cursor/skills/formalize-agent/SKILL.md). Replace `{{placeholders}}`.

---

```markdown
# Formalized agent: {{AGENT_NAME}}

## Provenance

| Field | Value |
|-------|--------|
| Root | `{{ROOT_PATH}}` |
| Additional files | {{FILES_LIST}} |
| Output | `{{OUTPUT_PATH}}` |
| Date | {{ISO_DATE}} |
| Agent kind | {{worker \| orchestrator \| hybrid}} (auto-detect {{confidence}}; override {{--kind or none}}) |
| Implementation framework | {{LangChain \| Strands}} (user-selected via HiTL for reference snippet) |
| Model reference | [KONVEXTRA_AGENTS.md]({{REL_KONVEXTRA}}) · [worker-orchestrator-model.md](reference/worker-orchestrator-model.md) |

## Informal summary

{{What the agent does, entrypoint, success criterion, main external dependencies.}}

## Source inventory

| Path | Role guess | Size | Notes |
|------|------------|------|-------|
| ... | skill \| hook \| tool \| mcp-server \| driver \| config | ... | ... |

## Classification

| Signal | Points to |
|--------|-----------|
| ... | worker \| orchestrator \| hybrid |

**Chosen kind:** {{worker \| orchestrator \| hybrid}}

## Component registry

| Id | Kind | Source input | Formalized | Synthesized .py | Synthesis manifest | Ingress |
|----|------|--------------|------------|-----------------|-------------------|---------|
| K1 | skill | ... | ... | ... | ... | run_skill |
| ... | ... | ... | ... | ... | ... | ... |

## Worker specification (include when kind is worker or hybrid per-vertex)

### Tuple

```text
W = (S, C, Σ, Δ, s₀, F)
```

- **S:** ...
- **C:** ...
- **Σ:** ...
- **s₀:** ...
- **F:** ...

### State inventory

| State | Intent | Context read | Context write | Admissible events | Registry refs |
|-------|--------|--------------|---------------|-------------------|---------------|
| ... | ... | ... | ... | ... | T1, K1, ... |

### Transition table

| From | Event / guard | Context update | To | Δ row |
|------|---------------|----------------|-----|-------|
| ... | ... | ... | ... | 1 |

### Context model

| Field | Worker | External | In P(s,c) |
|-------|--------|----------|-----------|
| ... | ... | ... | ... |

### State diagram

```mermaid
flowchart LR
  ...
```

## Goal-directed specification (W_G) — include when profile is goal_directed

Worker profile: `goal_directed` when driver implements plan → implement → evaluate with replan on rejection.

Reference: [goal-directed-efsm.md](goal-directed-efsm.md).

### Goal G

{{Goal text, constraints, acceptance criteria.}}

### Evaluation E and acceptance A

| Component | Definition |
|-----------|------------|
| E(x, g) | {{evaluation vector or diagnostics y}} |
| A(y, g) | {{Boolean or predicate; separate from E}} |

### Budget B

| Field | Limit | Debit rule |
|-------|-------|------------|
| iterations / tokens / time / tool_calls | ... | ... |

### W_G context schema

| Field | Role |
|-------|------|
| g | Goal |
| p_t | Plan |
| x_t | Candidate solution |
| y_t | Evaluation output |
| h_t | History (U updates) |
| b_t | Remaining budget |

### Macro-state mapping (PLAN / IMPLEMENT / EVALUATE)

| Macro | Micro states in this agent | P / I / E functions |
|-------|---------------------------|---------------------|
| PLAN | ... | P(g, x, h) |
| IMPLEMENT | ... | I(x, p) |
| EVALUATE | ... | E(x, g), A(y, g) |

### W_G transition table (macro)

| From | Guard | Update | To |
|------|-------|--------|-----|
| PLAN | B ok | p ← P(...) | IMPLEMENT |
| IMPLEMENT | authorized | x ← I(...) | EVALUATE |
| EVALUATE | A=1 | — | SUCCESS |
| EVALUATE | A=0 ∧ B | h ← U(...), b debit | PLAN |
| EVALUATE | A=0 ∧ ¬B | — | FAILURE |

### Verification (optional)

| Mechanism | Parameter | Behavior |
|-----------|-----------|----------|
| best x* retention | J or partial score | ... |
| stagnation | k, δ | ... |
| hard stop | T_max, B_max | ... |

### W_G diagram

```mermaid
flowchart LR
  PLAN --> IMPLEMENT
  IMPLEMENT --> EVALUATE
  EVALUATE -->|A ok| SUCCESS
  EVALUATE -->|retry| PLAN
  EVALUATE -->|budget| FAILURE
```

## Orchestrator specification (include when kind is orchestrator or hybrid)

### Tuple

```text
G = (V, E)
```

### Vertices

| Vertex | Worker / module | Completion predicate | On failure |
|--------|-----------------|----------------------|------------|
| ... | W_... or registry id | ... | skip deps \| abort |

### Edges

| From | To | Meaning |
|------|-----|---------|
| ... | ... | ... |

### Topological order

{{ordered list of V}}

### Scheduling diagram

```mermaid
flowchart LR
  ...
```

## Agent composition mapping

| Source artifact (inventory) | Konvextra role | W state / G vertex | Notes |
|-----------------------------|----------------|-------------------|-------|
| driver.py:main | Δ entry | s₀ | ... |
| SKILL.md | K | INVOKE_K | registry K1 |

## Reference implementation (agent driver sketch)

{{Annotated Python: imports registry modules; Δ or scheduler only; no nested functions; no type hints on drivers; CoT comments.}}

## Gaps and instruction-only regions

| Location | Issue | Recommendation |
|----------|-------|----------------|
| ... | ... | ... |

## Non-goals

- Not a full Konvextra runtime or LangGraph deployment
- Component bodies not duplicated here — see registry synthesized modules

## Next step

`/synthesize-agent {{OUTPUT_PATH}} --framework langchain|strands`
```