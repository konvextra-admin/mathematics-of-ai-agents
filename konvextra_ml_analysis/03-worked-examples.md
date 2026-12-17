# Worked examples: ImageNet and RLHF

Illustrative **W_G** decompositions—high level, not reproductions of proprietary stacks.

Framework: [01-mathematical-framework.md](01-mathematical-framework.md). Paradigm table: [02-learning-paradigms.md](02-learning-paradigms.md).

---

## Example A: ImageNet supervised training (ResNet-style CNN)

### Problem (**G**)

- **Task:** 1000-way image classification (ILSVRC / ImageNet-style).
- **Loss:** cross-entropy on labeled images.
- **Data:** train split for updates; val split for **EVALUATE** via **E** and early-stop **A**.

### Artifact (**x**)

Convolutional network parameters **θ** (e.g. ResNet blocks + linear head).

### Macro loop

```mermaid
stateDiagram-v2
  direction LR
  [*] --> PLAN
  PLAN --> IMPLEMENT
  IMPLEMENT --> EVALUATE
  EVALUATE --> SUCCESS: A_ok
  EVALUATE --> PLAN: not_A_epoch_left
  EVALUATE --> FAILURE: budget
  SUCCESS --> [*]
  FAILURE --> [*]
```

| Macro | Realization |
|-------|-------------|
| **PLAN** | Epoch index; `DataLoader` order (shuffle seed); optional augment policy |
| **IMPLEMENT** | Forward + backward on GPU minibatch; AdamW / SGD step on **θ** |
| **EVALUATE** | Full pass: top-1 / top-5 train & val; loss; update theta_star in **h_t** if val improves |
| **E**(x, g) | Vector **y** = (acc_train, acc_val, loss_val, …) |
| **A** | e.g. val top-1 ≥ target, or early stop when val plateaus with patience |
| **B** | Max epochs (e.g. 90), wall clock, GPU hours |
| **h_t** | Best checkpoint theta_star, metric log, current epoch |

### Transition table (condensed)

| Current | Guard | Next |
|---------|-------|------|
| PLAN | batches remain in epoch | IMPLEMENT |
| IMPLEMENT | backward OK | IMPLEMENT (next batch) or EVALUATE (epoch end) |
| EVALUATE | **A(y, g)** = 1 | SUCCESS |
| EVALUATE | ¬**A** ∧ epochs left ∧ **B** | PLAN (next epoch) |
| EVALUATE | ¬**A** ∧ ¬**B** | FAILURE |

### Degenerate but explicit W_G

No LLM **DECIDE** state: **Δ** is PyTorch training script. The value of the mapping is comparison—same **E** vs **A** split as a critique-driven research agent, and same **B** semantics as `max_epochs` vs `max_revisions`.

---

## Example B: Transformer alignment (RLHF-style stack)

Public descriptions (SFT → reward model → policy optimization) as **nested W_G**. Phases run sequentially; **θ** carries warm-starts in **c**.

```mermaid
flowchart TB
  subgraph phase1 [Phase1_SFT_W_G]
    P1[PLAN batches] --> I1[IMPLEMENT LM loss]
    I1 --> E1[EVALUATE val NLL]
  end
  subgraph phase2 [Phase2_RM_W_G]
    P2[PLAN pref pairs] --> I2[IMPLEMENT ranking loss]
    I2 --> E2[EVALUATE pref accuracy]
  end
  subgraph phase3 [Phase3_RL_W_G]
    P3[PLAN rollouts] --> I3[IMPLEMENT PPO step]
    I3 --> E3[EVALUATE return KL]
  end
  phase1 -->|theta_SFT| phase2
  phase2 -->|theta_RM trusted E| phase3
```

### Phase 1 — Supervised fine-tuning (SFT)

| Symbol | Instantiation |
|--------|---------------|
| **G** | Match human demonstration text (prompt → response pairs) |
| **θ** | Transformer weights (often init from base LM) |
| **I** | Minibatch cross-entropy on targets |
| **E** → **y** | Train / val NLL, perplexity |
| **A** | Val NLL below cap before RM training |

Standard supervised row from [02-learning-paradigms.md](02-learning-paradigms.md).

### Phase 2 — Reward modeling (RM)

| Symbol | Instantiation |
|--------|---------------|
| **G** | Prefer chosen over rejected completion for same prompt |
| **θ** | RM head (may share backbone with SFT) |
| **I** | Pairwise ranking / Bradley–Terry loss |
| **E** → **y** | Accuracy on held-out human preference set |
| **A** | RM accuracy ≥ bar **before** using scores in RL |

RM outputs are **E_surrogate** for policy training; **A** for deployment still needs trusted eval (phase 3 + offline harness).

### Phase 3 — RL fine-tune (e.g. PPO with KL penalty)

| Symbol | Instantiation |
|--------|---------------|
| **G** | Maximize reward while staying near π_ref (SFT policy), subject to KL ≤ δ |
| **θ** | Policy parameters |
| **PLAN** | Sample prompts; rollout π_θ |
| **IMPLEMENT** | Environment = token MDP; PPO clipped objective step |
| **E** → **y** | Mean reward, KL(π_θ‖π_ref), clip fraction, length stats |
| **A** | Safety benchmarks + human review + offline held-out tasks |
| **B** | PPO epochs, total rollout tokens |

**EVALUATE** separates rich **y** from **A**: high RM score alone ≠ ship.

### DPO variant (single-phase **W_G**)

Direct Preference Optimization folds preference learning into a supervised-style loss on (chosen, rejected) pairs without explicit online RL. Control shape unchanged:

- **G** = preference consistency + KL implicit in objective
- **I** = gradient on DPO loss
- **E** → **y** = preference margin on val; **A** = downstream safety eval

RM+RL becomes one loop with a different **I**—useful when formalizing “alignment training” without committing to PPO vs DPO implementation.

---

## Example C: CartPole twin agents

Same **G** and **A**, two **I** mechanisms: [examples/cartpole/CARTPOLE_W_G.md](examples/cartpole/CARTPOLE_W_G.md) documents REINFORCE (trusted policy-gradient **IMPLEMENT**) versus weight-space programming (LLM or stub **DECIDE** writes θ, assignment **IMPLEMENT**). Runnable drivers live under `examples/cartpole/`.

## Differentiable segments

SFT and DPO paths are largely autodiff-through-**f_θ** (see [05-differentiable-programming.md](05-differentiable-programming.md)). PPO adds stochastic **IMPLEMENT** (sampling actions); gradients use policy-gradient estimators, not backprop through discrete token choices alone.

---

## Relation to agent formalization

These examples are **training harnesses**, not Cursor agent trees. To formalize an agent that *runs* training scripts, use `/formalize-agent` and document any inner training job as sub-EFSM **K** or external tool **T**; see [GOAL_LOOP_CONVERT_EXAMPLE.md](../formalize_sdk_agents/GOAL_LOOP_CONVERT_EXAMPLE.md).