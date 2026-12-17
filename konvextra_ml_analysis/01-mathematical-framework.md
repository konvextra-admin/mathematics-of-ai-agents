# Mathematical framework: learning as W_G

Working reference. Parent model: [goal-directed-efsm.md](../formalize_sdk_agents/reference/goal-directed-efsm.md). Notation: [README.md](README.md). Narrative index: [README.md](README.md).

## Tuple

A training or RL procedure is a goal-directed worker:

```text
W_G = (S, C, Σ, Δ, s₀, F, G, E, B)
```

Acceptance **A(y, g) ∈ {0, 1}** is defined alongside **E** (not an extra tuple symbol). See [goal-directed-efsm.md](../formalize_sdk_agents/reference/goal-directed-efsm.md).

Macro-states: `S = { PLAN, IMPLEMENT, EVALUATE, SUCCESS, FAILURE }`. The learning-specific content lives in **G**, the artifact **x_t**, and trusted **P_plan** / **I** / **E**.

## Instantiation for ML

Canonical extended context (same as Konvextra agents):

```text
c_t = (g, p_t, x_t, y_t, h_t, b_t)
```

**ML profile** (this bundle):

| Field | ML meaning |
|-------|------------|
| g | Instance of goal spec **G** (task, dataset splits, loss family) |
| p_t | Plan: minibatch ξ_t, augment policy, LR η_t schedule, rollout config |
| x_t | Candidate artifact; identify **x_t ≡ θ_t** (model weights) |
| y_t | Diagnostics **y** = **E**(x_t, g) |
| h_t | Logs, trajectories, theta_star, optimizer state (m_t, v_t for Adam) |
| b_t | Remaining epochs, steps, wall clock |

| W_G symbol | ML interpretation |
|------------|-------------------|
| **G** | Problem spec: data law 𝒟 (or MDP), loss / return, constraints, deployment criteria |
| **x_t** | Learnable parameters θ_t (optimizer scalars live in **h_t** unless modeled as meta-**x**) |
| **PLAN** | **P_plan**: sampler, curriculum, rollout driver |
| **IMPLEMENT** | **I**(x_t, p_t): gradient step, EM, env step, policy update |
| **E** | Trusted evaluator **E**(x_t, g) → **y** |
| **A** | Stop / ship gate on **y** (separate from **E**) |
| **B** | Epoch, step, sample, or wall-clock caps |

## Iterative dynamics (supervised template)

At step t, with x_t = θ_t and minibatch ξ_t ⊆ D_train drawn per p_t:

```text
p_t ← P_plan(g, x_t, h_t, b_t)              # often: next ξ_t and η_t
x_{t+1} = I(x_t, p_t)                         # e.g. θ_t − η_t ∇_θ ℓ(θ_t; ξ_t)
y_{t+1} = E(x_{t+1}, g)                       # e.g. (R̂_train, R̂_val, accuracy)
h_{t+1} = U(h_t, p_t, x_{t+1}, y_{t+1})       # update theta_star if val improved
b_{t+1} = b_t − cost_t
```

Fixed `DataLoader` epochs are still **P_plan** with a deterministic policy. Curriculum makes **P_plan** nontrivial without an LLM.

```text
(PLAN, c_t) ≠ (PLAN, c_{t+1})   when x_t, h_t, or b_t changed
```

## Transition rule at EVALUATE

Macro state **EVALUATE**; evaluator **E** produces **y**:

```text
Δ(EVALUATE, c, e_done) =
  (SUCCESS, c')   if A(y, g) = 1
  (PLAN, c')      if A(y, g) = 0 and B(c')
  (FAILURE, c')   otherwise
```

## Population risk vs empirical metrics

**G** may define:

```text
R(θ) = E_{(x,y)~𝒟}[ ℓ(θ; x, y) ]
```

Finite-sample **EVALUATE**:

```text
R̂_val(θ) = (1/|D_val|) Σ_{(x,y)∈D_val} ℓ(θ; x, y)
```

**E**(θ, g) returns **y** = (R̂_train, R̂_val, calibration stats, …). **A** may require R̂_val ≤ ε or improvement over theta_star in **h_t**.

Critical distinction (shared with [AI_AGENT_HARNESS.md](../AI_AGENT_HARNESS.md)):

- Low R̂_val is evidence in **y**, not automatic **A** = 1 if the split or metric is wrong.
- **A** = 1 means the harness accepts the checkpoint for the stated purpose; it does not prove R(θ) is minimal.

## Structural subsumption

**Claim (structural):** Any loop

```text
repeat: select experience → update parameters → measure metrics → stop or continue
```

maps to **W_G** via **P_plan**, **I**, **E**, **A**, **B**.

**Non-claim:** Standard optimization or RL convergence results do not transfer when **P_plan** / **I** are LLM **DECIDE** proposals—shared control shape only.

Sibling specializations: [goal-directed-efsm.md](../formalize_sdk_agents/reference/goal-directed-efsm.md) (EA, meta-learning); this bundle (gradient / RL over θ).

## Degenerate W_G (trusted training loops)

When **Δ** is entirely deterministic application code and no LLM selects transitions, the worker is **degenerate** **W_G**—useful for comparing ImageNet training to critique-driven agents.

See [02-learning-paradigms.md](02-learning-paradigms.md), [04-gradient-optimizers.md](04-gradient-optimizers.md).