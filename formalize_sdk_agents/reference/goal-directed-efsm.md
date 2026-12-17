# Goal-directed workers (W_G)

Working reference for refinement and optimization-style agent loops. Theory summary: [KONVEXTRA_AGENTS.md §2.1](../../KONVEXTRA_AGENTS.md). Base worker symbols: [efsm-model.md](efsm-model.md). Formalize outputs: [output-template-agent.md](output-template-agent.md). Narrative: [GOAL_LOOP_CONVERT_EXAMPLE.md](../GOAL_LOOP_CONVERT_EXAMPLE.md).

## Tuple

A goal-directed worker extends the base worker with an explicit goal, evaluator, and budget policy:

```text
W_G = (S, C, Σ, Δ, s₀, F, G, E, B)
```

| Symbol | Meaning |
|--------|---------|
| S, C, Σ, Δ, s₀, F | Standard worker EFSM ([§2](../../KONVEXTRA_AGENTS.md)) |
| G | Goal specification (requirements, constraints, acceptance criteria) |
| E | Evaluation function: maps candidate artifact + goal → diagnostic **y** |
| B | Resource budget policy (tokens, time, tool calls, iteration cap) |

Canonical macro-states (finite **S**, revisitable):

```text
S = { PLAN, IMPLEMENT, EVALUATE, SUCCESS, FAILURE }
```

The agent explores a large solution space by mutating **extended context** while revisiting the same control labels.

## Extended context at iteration t

```text
c_t = (g, p_t, x_t, y_t, h_t, b_t)
```

| Field | Meaning |
|-------|---------|
| g | Target goal **G** (fixed or versioned) |
| p_t | Current plan from planner **P** |
| x_t | Current candidate solution (code, report, config) |
| y_t | Evaluation vector or diagnostics from **E** |
| h_t | History / accumulated feedback (prior plans, outcomes) |
| b_t | Remaining budget per **B** |

Important: `(PLAN, c_t) ≠ (PLAN, c_{t+1})` when history or candidates changed—even though the control label is the same.

## Planning, implementation, history update

| Phase | Function | Typical role |
|-------|----------|--------------|
| PLAN | `p_t = P(g, x_t, h_t)` or stochastic `π_θ` | DECIDE state(s); proposal only |
| IMPLEMENT | `x_{t+1} = I(x_t, p_t)` | Tools **T**, sub-skills **K**, authorized edits |
| EVALUATE | `y_{t+1} = E(x_{t+1}, g)` | Trusted observation (benchmark, tests, linter) |
| Accept | `A(y_{t+1}, g) ∈ {0,1}` | **Separate** from **E** — rich diagnostics may fail acceptance |
| Refine | `h_{t+1} = U(h_t, p_t, x_{t+1}, y_{t+1})`; `b_{t+1} = b_t - cost_t` | Deterministic context update |

## Canonical transition table

| Current | Guard | Context update | Next |
|---------|-------|----------------|------|
| PLAN | B allows iterate | `p_t ← P(g, x_t, h_t)` | IMPLEMENT |
| IMPLEMENT | Plan valid ∧ authorized | `x_{t+1} ← I(x_t, p_t)` | EVALUATE |
| EVALUATE | A(y, g) = 1 | record accepted x | SUCCESS |
| EVALUATE | A(y, g) = 0 ∧ B(c') | `U`, debit budget | PLAN |
| EVALUATE | A(y, g) = 0 ∧ ¬B(c') | failure record | FAILURE |

Piecewise **Δ** at EVALUATE (event `e_done`):

```text
Δ(EVALUATE, c, e_done) =
  (SUCCESS, c')     if A(y, g) = 1
  (PLAN, c')        if A(y, g) = 0 and B(c')
  (FAILURE, c')     otherwise
```

Production tables should add: invalid plan, execution exception, cancel, authorization denial.

## Macro vs micro states

Each macro state may expand to a sub-EFSM:

| Macro | Often contains |
|-------|----------------|
| PLAN | INGEST_GOAL, DECIDE_PLAN, … |
| IMPLEMENT | tool calls, **K** invoke, file writes |
| EVALUATE | run benchmark, DECIDE critique, apply **A** |

[formalize-agent](../../.cursor/skills/formalize-agent/SKILL.md) may document both macro **W_G** and micro **W** in one `*-agent-formalized.md`.

## Optimization view (optional)

Scalar objective `J(x) ≥ 0` measures distance to goal. Agent seeks feasible x with `J(x) ≤ ε` and constraints `g_j(x) ≤ 0`. Iteration:

```text
x_{t+1} = I(x_t, P(g, x_t, h_t))
```

| Classical optimization | Agentic refinement |
|------------------------|-------------------|
| Decision variable | Candidate artifact x |
| Objective | Evaluation **E** / **J** |
| Update rule | **P** + **I** |
| Constraints | Policies, hooks, **A** |
| History | Context **h_t** |
| Stopping | **A** and **B** |
| Optimizer | Harness + planning policy |

Goals may be pure constraint satisfaction (no scalar **J**). Feedback loops do **not** guarantee `J(x_{t+1}) < J(x_t)`.

## Evolutionary algorithms and meta-learning (specializations)

**W_G** fixes the **control skeleton**: revisitable PLAN → IMPLEMENT → EVALUATE, separate **E** vs **A**, budget **B**, and evolving context **h_t**. Evolutionary computation (EA) and meta-learning are **special cases** that differ mainly in what **x** denotes, whether **P** / **I** are variation operators, gradient steps, or LLM **DECIDE** proposals, and whether **E** is a trusted oracle or a learned surrogate.

```mermaid
flowchart TB
  subgraph WG [W_G_skeleton]
    PLAN[PLAN]
    IMPL[IMPLEMENT]
    EV[EVALUATE]
    PLAN --> IMPL --> EV
    EV -->|A_fail_B_ok| PLAN
  end
  EA[EA_population_in_h_t]
  MetaG[Meta_gradient_outer_theta]
  MetaNG[Meta_blackbox_outer_theta]
  EA -.->|instantiates| WG
  MetaG -.->|nested_or_two_timescale| WG
  MetaNG -.->|instantiates| WG
```

### Common mapping

| W_G | Role in iterative search |
|-----|---------------------------|
| **G** | Task spec, constraints, target fitness or meta-objective |
| **x_t** | Candidate(s): genotype, code artifact, weights θ or φ, prompt vector |
| **P** | Select parents, propose meta-update, replan after diagnostics |
| **I** | Mutation, crossover, edits, inner SGD step, tool execution |
| **E(x, g)** | Fitness, loss, benchmark vector, meta-loss across tasks |
| **A(y, g)** | Threshold, feasibility, elitism gate, deploy acceptance |
| **h_t** | Lineage, population, best-so-far x*, task-batch results |
| **B** | Generations, function evaluations, wall clock, inner-step cap |

Revisiting **PLAN** at generation t and t+1 with different **c** is the same phenomenon as in LLM replanning: `(PLAN, c_t) ≠ (PLAN, c_{t+1})`.

### Evolutionary algorithms

**Single-individual view:** one **x_t** per iteration; **I** applies variation; **E** returns fitness **y**; **A** checks “good enough” or improvement vs retained x*; **B** caps generations or evaluation count. Covers hill-climbing and (1+1)-evolution-strategy style loops.

**Population view:** extend **c_t** so **h_t** (or structured **x_t**) holds population P_t. **PLAN** = selection / parent choice; **IMPLEMENT** = crossover and mutation to offspring; **EVALUATE** = batch **E** on individuals, then survival and elitism via **A** and history update **U**. Genetic algorithms, evolution strategies, and CMA-ES differ in **P** / **I**, not in the macro **Δ** at EVALUATE.

| Family | Typical **P** | Typical **I** | In **h_t** |
|--------|---------------|---------------|------------|
| GA | Tournament / roulette selection | Crossover + bit-flip mutation | Population, generation index |
| ES | Parent sampling | Gaussian perturbation of σ | Strategy parameters, best fitness |
| CMA-ES | Distribution sampling | Rank-one/rank-μ update of covariance | Mean, covariance, step size |

**Agent connection:** an LLM can act as stochastic **P** / **I** on code or prompts while trusted **E** remains tests or benchmarks (see coding gateway exemplar below). Model self-grades are **E** without a trusted **A**—the same proposal-vs-evidence distinction as in [AI_AGENT_HARNESS.md](../../AI_AGENT_HARNESS.md).

### Gradient-based meta-learning

**Two time scales:** inner variable φ (fast, task-specific **x**) and meta-parameters θ (slow, carried in **c**).

- **Inner W_G** (per task): **IMPLEMENT** may be trusted optimization, e.g. `φ ← φ − α ∇_φ L_task(φ; θ)`, not necessarily an LLM **DECIDE** state. **EVALUATE** records task loss or metrics in **y**.
- **Outer W_G** (across tasks): after inner runs on a query batch, **E** aggregates meta-loss `L_meta(θ)`; **PLAN** / **IMPLEMENT** applies `θ ← θ − β ∇_θ L_meta(θ)` (MAML, Reptile, supervised fine-tuning). MAML uses K inner **IMPLEMENT** micro-steps before each outer **EVALUATE**.
- **LLM / agent instances:** weight fine-tuning, adapter tuning, RLHF (rollout **EVALUATE**, policy update as **IMPLEMENT**) share the same skeleton; **B** bounds inner steps K and outer epochs.

Gradient **I** on φ or θ can decrease a smooth **J** under standard assumptions; agentic **P** (LLM replanning) on artifact **x** does not inherit that guarantee—see optimization view above.

### Non-gradient meta-learning

Outer **θ** may be discrete or continuous: prompts, tool policies, harness knobs, architecture choices.

- **P** / **I**: random search, bandits, Bayesian optimization proposals, an evolutionary outer loop over θ, grid search, human edits.
- **E**: validation on a task distribution; **A**: minimum improvement δ before adopting a candidate (same spirit as harness Accept in [AI_AGENT_HARNESS.md](../../AI_AGENT_HARNESS.md) §7).

**Nested W_G:** an outer black-box or EA **PLAN** over θ, with an inner **W_G** per θ to solve tasks. Parallel inner workers at one meta-generation are population evaluations—not orchestrator DAG retry edges ([worker-orchestrator-model.md](worker-orchestrator-model.md)).

**Harness revision** (do not confuse with EA): improving the harness specification ℋ from traces 𝒟_n,

```text
H̃_{n+1} = G_rev(H_n, D_n)
```

is an outer **W_G**-shaped loop over configuration artifacts **x** = ℋ, with trusted **E** (held-out tasks, policy checks) and **A** gated on ΔJ ≥ δ—see [AI_AGENT_HARNESS.md](../../AI_AGENT_HARNESS.md) §7 (“Improving a harness”), not population genetics.

### What W_G adds beyond classical EA / ML papers

- Explicit **A** vs **E**, resource **B**, and DECIDE vs trusted **I** / **E** aligned with harness authorization.
- Documented best-x*, stagnation, and hard caps—often implicit in algorithms but required for agent safety narratives.
- **Structural subsumption only:** EA convergence or meta-learning generalization theorems do not automatically apply when **P** is an LLM proposal policy.

Further operational examples: [GOAL_LOOP_CONVERT_EXAMPLE.md](../GOAL_LOOP_CONVERT_EXAMPLE.md).

**Classical ML and RL.** Supervised, unsupervised, semi-supervised, self-supervised, and reinforcement learning are further **W_G** specializations (gradient or rollout **IMPLEMENT**, data sampling as **PLAN** / **P_plan**). Mathematical analysis, ImageNet and RLHF walkthroughs, optimizers, and differentiable-programming boundaries: [konvextra_ml_analysis/README.md](../../konvextra_ml_analysis/README.md). Runnable comparison: CartPole REINFORCE vs weight-space θ assignment — [CARTPOLE_W_G.md](../../konvextra_ml_analysis/examples/cartpole/CARTPOLE_W_G.md). In RL MDP notation use **T_env** for transitions; planner **P** here is **P_plan**, not the env kernel.

## Verification extensions (document in formalized spec)

| Mechanism | Idea |
|-----------|------|
| Best-known retention | Keep `x*` with best **J** or best partial **A** score |
| Stagnation | If improvement &lt; δ over k iterations → replan or FAILURE |
| Bounded execution | `t ≤ T_max`, Σ cost ≤ `B_max` |

See [PROBLEM_WITH_AGENTS.md](../../PROBLEM_WITH_AGENTS.md), [AI_AGENT_HARNESS.md](../../AI_AGENT_HARNESS.md) §6.

## Coding gateway exemplar (evaluation vector)

Goal: inference gateway with RPS ≥ 1000, p95 latency ≤ 100 ms, success rate ≥ 99.9%.

```text
E(x) = [ RPS(x), L_95(x), SuccessRate(x) ]^T

A(x) = 1  iff  RPS ≥ 1000 ∧ L_95 ≤ 100 ∧ SuccessRate ≥ 0.999
```

Hypothetical refinement (fixed benchmark workload; illustrative only):

| Iter | Change | RPS | p95 | Success | A |
|------|--------|-----|-----|---------|---|
| 0 | Baseline | 420 | 280 ms | 99.20% | 0 |
| 1 | Pooling | 680 | 170 ms | 99.60% | 0 |
| 2 | Workers | 1140 | 125 ms | 99.70% | 0 |
| 3 | Queue tune | 1080 | 85 ms | 99.95% | 1 |

Throughput can fall while **A** improves—another reason **E** and **A** stay separate.

## Relation to skills and orchestrators

- **Skill K** may implement one leg (e.g. IMPLEMENT-only verify sub-skill).
- **Orchestrator G** schedules separate workers; do not encode W_G retry as DAG back-edges ([worker-orchestrator-model.md](worker-orchestrator-model.md)).
- Hooks **H** observe boundaries (e.g. before commit); they do not replace **Δ(EVALUATE, …)** unless modeled as deny gates.

## Formalize / synthesize in this repo

No separate slash command: use `/formalize-agent` or `/formalize-skill` and include **## Goal-directed specification (W_G)** when signals match ([agent-component-map.md](agent-component-map.md)).

Examples: [naive-research-agent](../examples/naive-research-agent/), [claude-verified-change-skill-formalized.md](../examples/claude-verified-change-skill-formalized.md).