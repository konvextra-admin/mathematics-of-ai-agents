# CartPole: classic RL vs weight-space programming (W_G)

Two agents solve the same **G** with different **P_plan** / **I**. Notation: [../../README.md](../../README.md). RL background: [../../02-learning-paradigms.md](../../02-learning-paradigms.md). Autodiff contrast: [../../05-differentiable-programming.md](../../05-differentiable-programming.md).

## Shared specification

| Symbol | CartPole instantiation |
|--------|-------------------------|
| **G** | Gymnasium `CartPole-v1`; maximize undiscounted return (γ=1) |
| MDP | (𝒮, 𝒰, **T_env**, R, γ); env API implements **T_env** |
| **x_t** | θ ∈ **R^10** — linear softmax π_θ(u\|s) = softmax(Ws+b), W ∈ **R^{2×4} |
| **E(x, g) → y** | `y = {mean_return, std_return, episodes_run}` over trusted rollouts |
| **A(y, g)** | 1 iff `mean_return ≥ 475` (100-episode eval for SUCCESS) |
| **B** | Classic: `max_episodes`; weight-space: `max_iters` |

Files:

- [shared_policy.py](shared_policy.py) — π_θ and `load_theta_vector`
- [shared_rollout.py](shared_rollout.py) — **E_trusted**
- [classic_rl_driver.py](classic_rl_driver.py) — REINFORCE
- [weight_space_driver.py](weight_space_driver.py) — LLM/stub writes θ

## Side-by-side control

```mermaid
flowchart TB
  subgraph classic [classic_rl_W_G]
    C1[PLAN rollout] --> C2[IMPLEMENT REINFORCE DIFF]
    C2 --> C3[EVALUATE E_trusted]
    C3 -->|not A| C1
    C3 -->|A| CS[SUCCESS]
  end
  subgraph wspace [weight_space_W_G]
    W1[DECIDE propose theta NONDIFF] --> W2[IMPLEMENT load_theta STOP_GRAD]
    W2 --> W3[EVALUATE E_trusted]
    W3 -->|not A| W1
    W3 -->|A| WS[SUCCESS]
  end
```

## Transition tables

### Classic REINFORCE

| Macro | Action |
|-------|--------|
| **PLAN** | Sample episode with π_θ via **T_env** |
| **IMPLEMENT** | θ ← θ + Adam step on −∑ log π_θ(a_t\|s_t) · Ĝ_t (normalized returns) |
| **EVALUATE** | Every `eval_every` episodes: **E** on θ; final **A** uses 100 episodes |
| **Δ** | SUCCESS if **A**; else **PLAN** if episodes remain; else FAILURE |

### Weight-space

| Macro | Action |
|-------|--------|
| **PLAN / DECIDE** | LLM or stub outputs list of 10 floats |
| **IMPLEMENT** | Validate θ; `policy.load_theta_vector` (assignment, not ∇J) |
| **EVALUATE** | **E** on θ; **A** on 100-episode mean for SUCCESS |
| **Δ** | Same piecewise as classic |

## Mathematical qualification

### Classic RL

Objective (structural):

```text
J(θ) = E_{τ ~ π_θ}[ Σ_t γ^t r_t ]
```

**IMPLEMENT** uses Monte Carlo policy gradient:

```text
θ ← θ + α ∇_θ E[ Σ_t log π_θ(a_t|s_t) · G_t ]
```

(with return whitening in code for stability). This matches the RL row in [02-learning-paradigms.md](../../02-learning-paradigms.md): rollouts in **p_t**, trusted **E** from **T_env**, **I** as policy-improvement step. Under standard assumptions, **I** aims at local improvement of J; variance and non-convexity still apply. **∂J/∂θ** flows through log π — **DIFF** subgraph.

### Weight-space programming

**x_t** is the entire policy artifact. **DECIDE** maps language + **h_t** → θ_{t+1} ∈ **R^10**. **I** is:

```text
x_{t+1} = θ_{proposal}   (parse, clip, assign)
```

No guarantee that **I** approximates ∇J; this is black-box / LLM-guided search in weight space ([05-differentiable-programming.md](../../05-differentiable-programming.md): **NONDIFF** at assignment; env **E** is trusted, proposal is not). Fair comparison: same **E**, **A**, π_θ family, **B** semantics — only **P_plan** / **I** differ.

## Runbook

```bash
pip install -r konvextra_ml_analysis/examples/requirements.txt
python konvextra_ml_analysis/examples/cartpole/classic_rl_driver.py
python konvextra_ml_analysis/examples/cartpole/weight_space_driver.py
```

Optional LLM weights: set `OPENAI_API_KEY` (and optionally `OPENAI_MODEL`). Without a key, weight-space uses **stub** perturbations.

## Expected behavior

- **classic_rl:** Often reaches **A** within ~500–2000 episodes on CartPole-v1 with linear policy (seed-dependent).
- **weight_space (stub):** Usually **FAILURE** under budget — intentional pedagogy; shows same **A** can reject opaque θ proposals.
- **weight_space (LLM):** May or may not solve; still no policy-gradient guarantee on the outer loop.