# Konvextra ML analysis

**Learning paradigms as goal-directed workers (W_G)**

This bundle shows how classical machine learning—supervised, unsupervised, semi-supervised, self-supervised, and reinforcement learning—maps onto the same **PLAN → IMPLEMENT → EVALUATE** skeleton used for agents, evolution, and meta-learning. The mapping is **structural**: optimization and generalization theorems from ML apply only where **IMPLEMENT** and **EVALUATE** are trusted and satisfy their usual assumptions, not when planning is an LLM **DECIDE** state.

## Prerequisites

Read first:

- [KONVEXTRA_AGENTS.md — Goal-directed workers (W_G)](../KONVEXTRA_AGENTS.md) (§2)
- [goal-directed-efsm.md](../formalize_sdk_agents/reference/goal-directed-efsm.md) (tuple, **E** vs **A**, EA / meta-learning specializations)
- [efsm-model.md](../formalize_sdk_agents/reference/efsm-model.md) (DECIDE vs trusted **Δ**)

Related harness material: [AI_AGENT_HARNESS.md](../AI_AGENT_HARNESS.md) (proposal vs evidence; learned metrics as **E**).

## Notation (this bundle)

| Symbol | Meaning |
|--------|---------|
| **W_G** | Goal-directed worker; macro states **PLAN**, **IMPLEMENT**, **EVALUATE**, **SUCCESS**, **FAILURE** |
| Tuple | `W_G = (S, C, Σ, Δ, s₀, F, G, E, B)`; acceptance **A(y, g)** is separate from **E** ([goal-directed-efsm](../formalize_sdk_agents/reference/goal-directed-efsm.md)) |
| **c_t** | `(g, p_t, x_t, y_t, h_t, b_t)` — goal instance, plan, candidate artifact, diagnostics, history, budget |
| **ML profile** | `x_t ≡ θ_t` (weights); `p_t` holds minibatch ξ_t, LR schedule η_t, etc.; optimizer state often in **h_t** |
| **P_plan** | Experience / replan policy (alias **P** in ML-only text); not the MDP transition kernel |
| **I**, **U** | Implementer `I(x_t, p_t)`; history update **U** |
| **E**, **A** | Evaluator `E(x_t, g) → y`; acceptor `A(y, g) ∈ {0, 1}`; macro state is always spelled **EVALUATE** |
| **𝒟**, **D_train**, **D_val** | Data law vs finite splits |
| **R(θ)**, **R̂(θ)**, **ℓ** | Population risk, empirical risk, per-example loss |
| theta_star | Best checkpoint θ* stored in **h_t** |
| MDP (RL) | `(𝒮, 𝒰, T_env, R, γ)` — state space, **action** space 𝒰 (not acceptance **A**), env transition **T_env** |
| **π_θ(u \| s)** | Policy over actions u ∈ 𝒰 |
| Code tags | `DIFF`, `STOP_GRAD`, `NONDIFF` in [05-differentiable-programming.md](05-differentiable-programming.md) and [examples/annotated_diff_agent.py](examples/annotated_diff_agent.py) |

## Reading order

| Doc | Topic |
|-----|--------|
| [01-mathematical-framework.md](01-mathematical-framework.md) | Learning instantiated as **W_G**; risk minimization; **Δ** at EVALUATE |
| [02-learning-paradigms.md](02-learning-paradigms.md) | Supervised → RL as **G**, **E**, **A**, **I**, **PLAN** |
| [03-worked-examples.md](03-worked-examples.md) | ImageNet training; transformer RLHF (nested **W_G**) |
| [04-gradient-optimizers.md](04-gradient-optimizers.md) | SGD / Adam as trusted **IMPLEMENT**; schedules as **PLAN** |
| [05-differentiable-programming.md](05-differentiable-programming.md) | Autodiff through differentiable subgraphs; agent boundaries |
| [examples/cartpole/CARTPOLE_W_G.md](examples/cartpole/CARTPOLE_W_G.md) | CartPole: classic REINFORCE vs weight-space LLM/stub agents |

**Example code:** [examples/annotated_diff_agent.py](examples/annotated_diff_agent.py) — LangChain tool + PyTorch subgraph with `DIFF` / `STOP_GRAD` annotations (`pip install -r examples/requirements.txt`).

## CartPole agents (classic RL vs weight-space)

Twin **W_G** drivers on Gymnasium CartPole-v1 with the same **G**, **E**, **A**, and linear π_θ, contrasting REINFORCE (**DIFF** **I**) with LLM/stub **weight-space** assignment (**NONDIFF** **DECIDE**).

- Doc: [examples/cartpole/CARTPOLE_W_G.md](examples/cartpole/CARTPOLE_W_G.md)
- Run: `python examples/cartpole/classic_rl_driver.py` and `python examples/cartpole/weight_space_driver.py`

```mermaid
flowchart LR
  WG[W_G_goal_directed_efsm]
  ML01[01_mathematical_framework]
  ML02[02_learning_paradigms]
  ML03[03_examples]
  ML04[04_grad_optimizers]
  ML05[05_diff_programming]
  WG --> ML01
  ML01 --> ML02
  ML02 --> ML03
  ML02 --> ML04
  ML04 --> ML05
  ML03 --> ML05
```

## How this relates to agents

| Setting | Typical **x** | Typical **PLAN** / **I** |
|---------|---------------|--------------------------|
| Supervised training | weights θ | DataLoader; gradient step |
| RL / RLHF | policy θ | Rollout; PPO / DPO update |
| Code / tool agent | artifact x | LLM **DECIDE**; tools **T** |

The same acceptance split applies everywhere: evaluator **E(x, g) → y** vs acceptor **A(y, g)** and budget **B** (macro state **EVALUATE** runs **E**).

Agent formalization in this repo: [formalize_sdk_agents/README.md](../formalize_sdk_agents/README.md) (operational `/formalize-*` path, separate from this theory bundle).