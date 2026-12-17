# Gradient-based optimizers and W_G

How SGD-family methods sit in **IMPLEMENT**, how schedules sit in **PLAN**, and when descent guarantees apply. Notation: [README.md](README.md). Framework: [01-mathematical-framework.md](01-mathematical-framework.md).

## IMPLEMENT as trusted update

Minibatch loss `L(θ; ξ)` with **x_t = θ_t** and batch ξ ⊂ **p_t**:

**SGD:**

```text
x_{t+1} = I(x_t, p_t) = x_t − η_t ∇_θ L(θ_t; ξ_t)
```

**Momentum** (velocity v_t in **h_t**):

```text
v_{t+1} = μ v_t + grad_t
x_{t+1} = x_t − η_t v_{t+1}
```

**Adam** (m_t, v_t in **h_t**):

```text
m_{t+1} = β_1 m_t + (1−β_1) grad_t
v_{t+1} = β_2 v_t + (1−β_2) grad_t^2
x_{t+1} = x_t − η_t m̂_{t+1} / (√v̂_{t+1} + ε_adam)
```

Here `grad_t = ∇_θ L(θ_t; ξ_t)` (not to be confused with goal instance **g**). Each rule is deterministic **I(x_t, p_t)** given ξ_t and optimizer state in **h_t**.

| Optimizer | Extra state in **h_t** | Trusted **I**? |
|-----------|------------------------|----------------|
| SGD | — | Yes |
| Momentum | v_t | Yes |
| Adam | m_t, v_t, step counter | Yes |
| AdamW | same + decoupled weight decay | Yes |

PPO **IMPLEMENT** is trusted code but **p_t** carries trajectories and `grad_t` is a score estimate—not ∇ of a fixed batch loss.

## PLAN: learning-rate and batch schedule

**η_t** from **P_plan**:

```text
η_t = schedule(step_t; hyperparams)    # stored in p_t or derived from h_t
```

Curriculum is **P_plan(g, x_t, h_t, b_t)** with nontrivial **y** dependence. Learned schedules reintroduce meta-parameters as outer **x**.

| **P_plan** source | Typical descent guarantee on **x** = θ |
|-------------------|--------------------------------------|
| DataLoader + fixed schedule | Smooth ℓ, small η assumptions |
| LLM **DECIDE** replan | None from convex / smooth analysis |

## Connection to scalar **J**

[goal-directed-efsm.md](../formalize_sdk_agents/reference/goal-directed-efsm.md) uses **J(x)**. Here **x = θ**:

```text
J(θ) = R̂_train(θ)   or   R(θ)
```

Full-batch gradient descent with small η can decrease smooth **J** locally; minibatch / Adam add noise.

Macro **EVALUATE** uses val **y** for **A**; retain theta_star in **h_t** when train **J** falls but val rises.

## When W_G cautions matter

| Phenomenon | **W_G** reading |
|------------|-----------------|
| Early stopping | **A** on val while train loss decreases |
| Test-set leakage | **A** touches data that should be one-shot **E** |
| Non-convex loss | Multiple minima; track theta_star |
| RL non-stationarity | **E** depends on π_{θ_t} |
| Mixed precision / NaN | **Δ** → FAILURE or skip |

## Automatic differentiation

**IMPLEMENT** assumes `grad_t` from autodiff through **f_θ** ([05-differentiable-programming.md](05-differentiable-programming.md)). Optimizers do not differentiate through **Δ** or hooks.

## RLHF interaction

- **SFT / DPO:** Adam on LM loss as above.
- **PPO:** Adam on surrogate; **P_plan** supplies rollouts; `grad_t` uses advantages.

Phase diagram: [03-worked-examples.md](03-worked-examples.md).