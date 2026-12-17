# Goal-directed refinement loops (W_G) — conversion example

How **plan → implement → evaluate** agents map to Konvextra **W_G**, and how to formalize them with existing slash commands. Theory: [reference/goal-directed-efsm.md](reference/goal-directed-efsm.md), [KONVEXTRA_AGENTS.md](../KONVEXTRA_AGENTS.md) (Goal-directed workers).

## Canonical loop

```text
W_G = (S, C, Σ, Δ, s₀, F, G, E, B)
S = { PLAN, IMPLEMENT, EVALUATE, SUCCESS, FAILURE }
```

```mermaid
flowchart LR
  PLAN --> IMPLEMENT
  IMPLEMENT --> EVALUATE
  EVALUATE -->|A_ok| SUCCESS
  EVALUATE -->|retry_and_B_ok| PLAN
  EVALUATE -->|budget| FAILURE
```

Context: `c_t = (g, p_t, x_t, y_t, h_t, b_t)`. Evaluation `y = E(x,g)` is separate from acceptance `A(y,g)`.

## Example 1: naive-research-agent

Source: [examples/naive-research-agent/](examples/naive-research-agent/). Formalized: [naive-research-agent-agent-formalized.md](examples/naive-research-agent/naive-research-agent-agent-formalized.md).

| W_G | This agent |
|-----|------------|
| **G** | `question` from `data/question.md` |
| **x_t** | `report_body` |
| **P** | `PLAN_READ`, `DRAFT`, `REVISE` (LLM DECIDE) |
| **I** | `READ_NOTES`, `WRITE_REPORT` (tools) |
| **E** | `propose_critique` → `critique_feedback` |
| **A** | `critique_satisfied` |
| **B** | `revision_attempts` vs `max_revisions`; loop CRITIQUE → REVISE → WRITE |

Macro mapping:

| Macro | Micro states |
|-------|--------------|
| PLAN | INIT, PLAN_READ, DRAFT, REVISE |
| IMPLEMENT | READ_NOTES, WRITE_REPORT |
| EVALUATE | CRITIQUE |

Formalize:

```text
/formalize-agent --root formalize_sdk_agents/examples/naive-research-agent --skip-bootstrap
```

## Example 2: claude-verified-change (skill K)

Source: [examples/claude-verified-change-skill.md](examples/claude-verified-change-skill.md). Formalized: [examples/claude-verified-change-skill-formalized.md](examples/claude-verified-change-skill-formalized.md).

| W_G | Skill fragment |
|-----|----------------|
| IMPLEMENT | MODIFY, RUN_TESTS |
| EVALUATE | EVALUATE on `test_result` |
| PLAN | REPAIR replans after failed tests |
| **B** | **Missing in source** — gap: suggest `max_attempts` in **C** |

Formalize:

```text
/formalize-skill formalize_sdk_agents/examples/claude-verified-change-skill.md
```

## Gateway benchmark (documentation-only E)

Illustrative inference-gateway goal ([goal-directed-efsm.md](reference/goal-directed-efsm.md)):

| Iter | Change | RPS | p95 | Success | A |
|------|--------|-----|-----|---------|---|
| 0 | Baseline | 420 | 280 ms | 99.20% | 0 |
| 1 | Pooling | 680 | 170 ms | 99.60% | 0 |
| 2 | Workers | 1140 | 125 ms | 99.70% | 0 |
| 3 | Queue tune | 1080 | 85 ms | 99.95% | 1 |

No in-repo driver for this table yet—use it when writing **E** and **A** sections in a new formalization.

## Pitfalls (no convergence guarantee)

Loops do not ensure improvement every iteration. See [PROBLEM_WITH_AGENTS.md](../PROBLEM_WITH_AGENTS.md), [AI_AGENT_HARNESS.md](../AI_AGENT_HARNESS.md) §6. Document optional **x***, stagnation **δ**, and **B_max** in formalized **W_G** blocks.

## Related

| Doc | Use |
|-----|-----|
| [AGENT_CONVERT_EXAMPLE.md](AGENT_CONVERT_EXAMPLE.md) | Agent tree formalize |
| [CLAUDE_SKILL_EXAMPLE.md](CLAUDE_SKILL_EXAMPLE.md) | Claude procedure inputs |
| [README.md](README.md) | How-to |