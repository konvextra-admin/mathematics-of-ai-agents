# EFSM model (Konvextra condensed)

Source of truth: [KONVEXTRA_AGENTS.md](../../KONVEXTRA_AGENTS.md) Sections 2, 3, and 7. This file is a working reference for formalizing Cursor skills.

## Worker EFSM

```text
W = (S, C, Σ, Δ, s₀, F)
```

| Symbol | Meaning |
|--------|---------|
| S | Finite set of control states |
| C | Domain of extended context values |
| Σ | Set of events |
| Δ | Transition rule |
| s₀ | Initial control state |
| F | Terminal control states |

Configuration at time t:

```text
zₜ = (sₜ, cₜ)
```

Deterministic transition (when event eₜ is admissible):

```text
(sₜ₊₁, cₜ₊₁) = Δ(sₜ, cₜ, eₜ)
```

**Design rule:** The LLM may *propose* actions; the application (Δ) chooses the next control state using guards and trusted observations—not unconstrained model text like `"DONE"`.

Exemplar pattern: `repair_worker` in KONVEXTRA §2 (REPAIR → TEST → EVALUATE → SUCCESS | FAILURE, with `max_attempts` in context).

Goal-directed macro loop **W_G**: PLAN → IMPLEMENT → EVALUATE with explicit **G**, **E**, acceptance **A**, and budget **B**—see [goal-directed-efsm.md](goal-directed-efsm.md) and KONVEXTRA §2 (Goal-directed workers). Repair-style skills are often micro-states inside IMPLEMENT or EVALUATE, not a substitute for documenting **A** separate from **E**.

## Skill as sub-EFSM

A reusable skill K embeds in a worker:

```text
K = (Sₖ, Cₖ, Σₖ, Δₖ, sₖ₀, Fₖ)
```

- Entry from parent worker: event e.g. `INVOKE_SKILL_K` at parent state, handoff into `sₖ₀`.
- Exit: terminal in `Fₖ` returns status to parent (e.g. SUCCESS / FAILURE).
- Exemplar: `extraction_skill` in KONVEXTRA §7 (READ → EXTRACT → VALIDATE → SUCCESS | FAILURE).

Markdown that only *describes* a procedure is not K by itself; formalization should label instruction-only regions and the executable EFSM you extract or recommend.

## Context (three notions)

| Concept | Role in formalization |
|---------|------------------------|
| Worker context cₜ | Task inputs, counters, tool observations, intermediate results—**state in C** |
| External context xₜ | Files, DB, MCP resources—not all of C until observed |
| LLM context mₜ | `mₜ = P(sₜ, cₜ)`—what the model sees for one call; subset of instructions + selected c |

Tool call (simplified):

```text
(oₜ, ωₜ₊₁) = T(aₜ, ωₜ)
(sₜ₊₁, cₜ₊₁) = Δ(sₜ, cₜ, eₜ)   # eₜ carries observation oₜ or failure
```

## Events (typical Σ for skills)

Use stable event ids in transition tables:

| Event kind | Example id | Notes |
|------------|------------|--------|
| Start | `START` | Enter s₀ |
| User / task input | `TASK_RECEIVED` | Initializes c |
| Script finished | `SCRIPT_OK` / `SCRIPT_FAIL` | Exit code or validation |
| Tool observation | `TOOL_RESULT` | Payload in c |
| Hook (side effect) | `HOOK_<name>` | Does not replace Δ unless skill says so |
| LLM proposal consumed | `PROPOSAL_ACCEPTED` / `PROPOSAL_REJECTED` | After guard checks |
| Terminal | `COMPLETE` | Only via Δ into F |

## Guards

Express guards as boolean predicates on `(s, c, e)`:

```text
guard_retry(s, c, e) = (s = EVALUATE ∧ c.passed = false ∧ c.attempts < c.max_attempts)
```

Hooks (KONVEXTRA §6): `should_record(event, state, result)` style—interventions with explicit guards, not implicit callback names.

## Framework adapters (proposal only)

Outer EFSM driver owns Δ. LLM adapters from [AI_AGENT_HARNESS.md](../../AI_AGENT_HARNESS.md) §5:

- **LangChain:** one structured proposal per call (`with_structured_output` + `invoke`).
- **Strands:** `Agent(..., tools=[])` + `structured_output_model`; fresh agent per proposal; outer loop counts **proposal attempts**.

Do not register autonomous tools on the inner agent without per-call authorization at the tool boundary.