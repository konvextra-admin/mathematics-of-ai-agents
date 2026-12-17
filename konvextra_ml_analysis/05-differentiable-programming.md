# Differentiable programming and agent components

Where autodiff applies in a Konvextra worker, where it stops, and how to compose hybrid graphs. Notation: [README.md](README.md). EFSM design: [efsm-model.md](../formalize_sdk_agents/reference/efsm-model.md). Examples: [03-worked-examples.md](03-worked-examples.md).

## Principle

Backpropagation flows through **differentiable** implementations. Discrete transitions **Δ**, authorization, hooks **H**, and most tool calls **T** are **non-differentiable** guards or black boxes.

Treat the system as a **hybrid computer**:

```text
(composable differentiable f_θ) ∘ (deterministic Δ) ∘ (black-box T, H)
```

Training differentiates where the graph is smooth; agent engineering makes those regions explicit in formal specs.

```mermaid
flowchart LR
  subgraph diff [Differentiable_subgraph]
    theta[theta]
    ftheta[f_theta]
    loss[loss_tensor]
    theta --> ftheta --> loss
  end
  subgraph nondiff [Non_differentiable_agent_path]
    theta2[theta]
    llm[LLM_DECIDE]
    tool[Tool_T]
    tests[E_discrete_tests]
    theta2 --> llm --> tool --> tests
  end
```

## Component table

| Konvextra piece | Typical ∂/∂θ | Notes |
|-----------------|--------------|--------|
| Neural **f_θ** in worker | Yes | Standard autodiff |
| **IMPLEMENT** = gradient step on **ℓ** | Yes w.r.t. **θ** if **ℓ** smooth | **I** uses `grad_t` = ∇**ℓ** |
| **E** = tensor loss / metric | Often yes | Same graph as **f_θ** |
| **E** = unit tests, SQL, file diff | No | Boolean or discrete |
| **DECIDE** (LLM token / tool choice) | No | REINFORCE, ST estimators, soft prompts |
| Tool **T**, MCP, file I/O | No | Optional surrogate **ŷ** |
| Hook **H** deny / allow | No | Hard mask on actions |
| Orchestrator DAG routing | No | Unless relaxed soft assignment |
| Sub-skill **K** (pure torch module) | Yes inside **K** | Mark boundary at invoke / return |

[efsm-model.md](../formalize_sdk_agents/reference/efsm-model.md) requires **Δ** to choose the next state from guards and trusted observations—not from unconstrained model text. That separation is also an **autodiff boundary**: the LLM proposes; **Δ** and **I** execute trusted math.

## End-to-end paths that *are* differentiable

1. **Supervised / SFT:** **ξ** → **f_θ** → **ℓ** → **I** (Adam). Full graph in one **W_G** without DECIDE.
2. **Self-supervised pretrain:** same, with **ℓ_pretext**.
3. **DPO:** preference loss as function of **f_θ** logits on chosen / rejected; single backward pass.

Formalization tip: tag states `IMPLEMENT_gradient` vs `IMPLEMENT_tool` in `*-formalized.md` when mixing both in one agent.

## Paths that are only partially differentiable

1. **RL / PPO:** **f_θ** is differentiable; sampling actions is not. Policy-gradient **IMPLEMENT** uses score-function or reparameterization where available (continuous actions), not plain `loss.backward()` through argmax tokens.

2. **RLHF phase 3:** rollouts (discrete) + surrogate loss (differentiable w.r.t. **θ** on logits that produced samples).

3. **LLM + tools:** differentiate soft prompts or last-layer adapters **θ** while tool results enter **c** as constants w.r.t. **θ** (stop-gradient from **T**).

## “Differentiate through agent if possible”

Practical recipe aligned with **W_G**:

1. Identify largest sub-EFSM where every **IMPLEMENT** and **E** step is tensor math → mark **differentiable_block**.
2. List breakpoints: every **DECIDE**, **T** invoke, **H** with `g=1`, **A** on discrete tests.
3. For training, restrict **∇** to **differentiable_block**; use RL or black-box **PLAN** for discrete choices.
4. In harness terms: learned RM is **E_surrogate**; do not backprop deployment **A** through unvalidated **E**.

Nested **K**: a verification skill that only runs pytest is non-diff; a **K** that is a torch loss module is diff until its terminal discrete **A**.

## Surrogates and straight-through

When engineers backprop through discrete ops:

- **Straight-through estimator:** forward hard, backward soft (document as approximate **I**).
- **Surrogate model** of **T** or environment: **ŷ** differentiable; true **E** remains for **A** on trusted path.

These do not merge **E** and **A**; they add a training-time **E_train** while keeping **E_eval** for acceptance.

## Relation to ML analysis bundle

| Doc | Role |
|-----|------|
| [02-learning-paradigms.md](02-learning-paradigms.md) | Mostly differentiable **I** |
| [04-gradient-optimizers.md](04-gradient-optimizers.md) | **I** consumes **g** from autodiff |
| This file | Agent full stack: hybrid graphs |

Goal-directed agents with code critique loops ([naive-research-agent](../formalize_sdk_agents/examples/naive-research-agent/)) are predominantly non-diff at macro **EVALUATE** (critique + tests); fine-tuning the critic LM would be a partial diff subgraph.

## Annotated hybrid graph (LangChain + PyTorch)

Runnable sketches: [examples/annotated_diff_agent.py](examples/annotated_diff_agent.py) (LangChain tool + torch head) and [examples/cartpole/](examples/cartpole/) (REINFORCE **DIFF** vs weight-space **STOP_GRAD** assignment on the same π_θ). Install: `pip install -r examples/requirements.txt`. Tags follow [README notation](README.md): **DIFF**, **STOP_GRAD**, **NONDIFF**.

```mermaid
flowchart TB
  subgraph nondiff_plan [PLAN_nondiff]
    LC_Plan[LangChain_tool_choice]
  end
  subgraph diff_impl [IMPLEMENT_diff]
    Emb[trainable_embeddings_theta]
    Head[linear_head_torch]
    Loss[ce_loss]
    Emb --> Head --> Loss
  end
  subgraph nondiff_tool [Tool_STOP_GRAD]
    ReadT[read_context_tool]
  end
  subgraph nondiff_eval [EVALUATE_nondiff]
    PyTest[pytest_A]
  end
  LC_Plan --> ReadT
  ReadT -->|"detach"| Emb
  Loss -->|"backward to Emb Head only"| Head
  Head --> PyTest
```

Optional **NONDIFF DECIDE**: binding `ChatOpenAI` for structured tool choice sits in **PLAN** / **DECIDE**; gradients do not flow through token or tool-selection logits in this example.

| Graph node | W_G | ∂/∂θ | Konvextra |
|------------|-----|------|-----------|
| LangChain tool registry / invoke | **PLAN** + **T** | No | Tool **T**; `@tool` wrapper |
| `read_context_features` | **IMPLEMENT** | **STOP_GRAD** | Returns detached tensor |
| `TrainableHead.prompt` | **x_t** = θ | **DIFF** | Candidate artifact |
| `encoder`, `head`, `cross_entropy` | **IMPLEMENT** | **DIFF** | Trusted torch **I** |
| `loss.backward()` | **EVALUATE** / train **y** | **DIFF** | **E** on tensor loss |
| `discrete_acceptance_stub` | **EVALUATE** | **NONDIFF** | **A(y, g)** boolean |
| Production `ChatOpenAI` bind | **DECIDE** | **NONDIFF** | π_θ proposals |

### Code walkthrough

LangChain tool with **STOP_GRAD** (tool path not in autodiff graph):

```21:32:konvextra_ml_analysis/examples/annotated_diff_agent.py
@tool
def read_context_features(path_hint):
    """
    W_G: IMPLEMENT_tool | STOP_GRAD | T
    CoT: Tool reads workspace context; output is constant w.r.t. trainable theta.
    """
    # Step 1: In production, path_hint selects notes on disk via authorized tool_core.
    # Step 2: Here we synthesize a feature vector and detach so backward skips the tool.
    raw = torch.randn(FEATURE_DIM)
    return raw.detach()
```

Trainable **IMPLEMENT** block (**DIFF**):

```35:53:konvextra_ml_analysis/examples/annotated_diff_agent.py
class TrainableHead(nn.Module):
    """
    W_G: IMPLEMENT_diff | DIFF | I(x_t, p_t) on x_t = theta
    CoT: Prompt adapter plus linear map defines f_theta on frozen features.
    """
    ...
    def forward(self, features):
        # Step 1: Encode detached tool features (no grad into tool path).
        # Step 2: Combine with trainable prompt and classify.
        h = self.encoder(features) + self.prompt
```

One training step: tool invoke → forward → **EVALUATE** loss → `backward`:

```72:91:konvextra_ml_analysis/examples/annotated_diff_agent.py
    features = read_context_features.invoke({"path_hint": path_hint})
    ...
    loss = F.cross_entropy(logits.unsqueeze(0), target)
    loss.backward()
```

Formalization tip: tag micro-states `IMPLEMENT_gradient` vs `IMPLEMENT_tool` in `*-formalized.md` when a single worker mixes both paths.