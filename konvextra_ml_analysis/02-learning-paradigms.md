# Learning paradigms as W_G specializations

Maps supervised, unsupervised, semi-supervised, self-supervised, and reinforcement learning onto **W_G** symbols. Framework: [01-mathematical-framework.md](01-mathematical-framework.md). Notation: [README.md](README.md).

Per-example loss (defined once):

```text
ℓ(θ; x, y) := L(f_θ(x), y)
```

Shorthand **ℓ(θ; x, y)** below uses this form.

## Master mapping

| Paradigm | **G** (goal spec) | **y** from **E**(x, g) | **A(y, g)** | **IMPLEMENT** / **PLAN** |
|----------|-------------------|------------------------|-------------|---------------------------|
| Supervised | Labeled 𝒟, loss ℓ | Train / val loss, accuracy | Val threshold or theta_star rule | **P_plan**: batch; **I**: ∇ on ξ ⊂ D_train |
| Unsupervised | Generative / clustering objective | ELBO, recon NLL, silhouette | Held-out stability | **I**: gradient / EM on unlabeled ξ |
| Semi-supervised | 𝒟_L, 𝒟_U, λ-weighted objective | L_sup, L_unsup, total | Val on 𝒟_L | Mixed batches; **P_plan** may anneal λ_t |
| Self-supervised | Pretext task on 𝒟 | Pretrain loss; probe metrics | Probe **A** on downstream **G′** | Phase-1 **W_G** then **G ← G′** with warm x = θ |
| RL | MDP (𝒮, 𝒰, T_env, R, γ), constraints | Return, KL(π_θ‖π_ref), safety | Harness + constraints | Rollout + policy **I**; non-stationary **y_t** |

**B** caps steps or wall clock. **h_t** holds theta_star, logs, (RL) trajectories. Macro **EVALUATE** always runs evaluator **E**; do not confuse macro state with function **E**.

---

## Supervised learning

**G** fixes labeled 𝒟 (or finite D_train, D_val) and ℓ.

**P_plan** draws ξ_t ⊂ D_train into **p_t**. **IMPLEMENT**:

```text
x_{t+1} = x_t − η_t (1/|ξ_t|) Σ_{(x,y)∈ξ_t} ∇_θ ℓ(θ_t; x, y)    with x_t = θ_t
```

**E** returns **y** with R̂_train, R̂_val, task metrics. **A** might require val accuracy ≥ 76% or patience on theta_star.

---

## Unsupervised learning

**G** defines structure without labels (density, latents, clusters).

- Generative: **y** includes ELBO and holdout recon NLL.
- Clustering: **y** includes within / between scores; **I** alternates assignments and representation gradients.

**A** is often “holdout metric plateau” or an external downstream check. **P_plan** sees unlabeled ξ only.

---

## Semi-supervised learning

```text
L(θ) = L_sup(θ; 𝒟_L) + λ L_unsup(θ; 𝒟_U)
```

**E** returns **y** = (L_sup, L_unsup, L_total) plus val on 𝒟_L. **P_plan** may schedule λ_t in **h_t**.

**A** on labeled val (or safety eval), not on L_unsup alone.

---

## Self-supervised learning

Phase 1 **G**: pretext (MLM, contrastive, …):

```text
L_pretext(θ) = E_{x~𝒟}[ ℓ_pretext(f_θ, x) ]
```

Same **W_G** as supervised with pretext ℓ. **y** tracks pretrain loss and probes.

Phase 2: new **G′** (e.g. few-shot classification); warm-start x_0 = θ from **h_t**; nested goal change.

**A** on downstream **G′**; strong pretrain **y** alone does not imply **A** = 1.

---

## Reinforcement learning

**G** specifies MDP (𝒮, 𝒰, T_env, R, γ) and constraints. **x_t = θ_t** for π_θ(u|s), u ∈ 𝒰.

One macro iteration:

1. **PLAN / IMPLEMENT (rollout):** T_env and π_θ; store trajectories in **h_t**.
2. **EVALUATE:** **E** computes returns, advantages, KL in **y**.
3. **IMPLEMENT (update):** policy-gradient **I**(x_t, p_t).

Learned critics contribute to **y**; treat as **E_surrogate** unless validated for **A**.

**y_t** depends on π_{θ_t} (non-stationary); macro loop unchanged.

**A** for deploy: KL caps, offline eval, human review ([AI_AGENT_HARNESS.md](../AI_AGENT_HARNESS.md)).

---

## Learned metrics vs acceptance

Reward models and LLM-as-judge scores populate **y** like **E_surrogate**. **A** should use trusted **E** slices (human val, env, tests).

In formalized specs:

- **E_trusted** — env, tests, human-labeled val
- **E_surrogate** — RM, self-critique
- **A** — trusted criteria only

---

## Next

- [03-worked-examples.md](03-worked-examples.md)
- [04-gradient-optimizers.md](04-gradient-optimizers.md)
- [05-differentiable-programming.md](05-differentiable-programming.md)