"""
Hybrid W_G training step: LangChain tool (NONDIFF) + PyTorch head (DIFF).

INGRESS: run_training_step(deps=None) -> (loss_value, theta_norm)
Smoke: python annotated_diff_agent.py (no API key).

Graph map: konvextra_ml_analysis/05-differentiable-programming.md
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from langchain_core.tools import tool

FEATURE_DIM = 16
NUM_CLASSES = 4
PROMPT_DIM = 8


# NONDIFF: binding tools mirrors LangChain agent tool registry; no grad through choices.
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


class TrainableHead(nn.Module):
    """
    W_G: IMPLEMENT_diff | DIFF | I(x_t, p_t) on x_t = theta
    CoT: Prompt adapter plus linear map defines f_theta on frozen features.
    """

    def __init__(self):
        super().__init__()
        # DIFF: nn.Parameter is x_t in the ML profile.
        self.prompt = nn.Parameter(torch.zeros(PROMPT_DIM))
        self.encoder = nn.Linear(FEATURE_DIM, PROMPT_DIM)
        self.head = nn.Linear(PROMPT_DIM, NUM_CLASSES)

    def forward(self, features):
        # Step 1: Encode detached tool features (no grad into tool path).
        # Step 2: Combine with trainable prompt and classify.
        h = self.encoder(features) + self.prompt
        h = F.relu(h)
        return self.head(h)


def make_synthetic_batch():
    """
    W_G: PLAN | P_plan
    CoT: p_t carries synthetic label batch for the training smoke test.
    """
    labels = torch.randint(0, NUM_CLASSES, (3,))
    return labels


def run_training_step(deps=None):
    """
    One macro cycle: PLAN -> IMPLEMENT (tool + diff) -> EVALUATE (loss) -> backward.

    CoT: Orchestrate LangChain tool invoke then torch loss; discrete critique omitted.
    Returns loss scalar and L2 norm of prompt parameter for smoke checks.
    """
    # W_G: PLAN | NONDIFF | P_plan — choose tool and build p_t (labels here).
    labels = make_synthetic_batch()
    path_hint = "notes/konvextra_worker.md"

    # W_G: IMPLEMENT | STOP_GRAD | LangChain tool T
    features = read_context_features.invoke({"path_hint": path_hint})

    # W_G: IMPLEMENT | DIFF | I(x_t, p_t)
    model = TrainableHead()
    logits = model(features)
    target = labels[0:1]
    loss = F.cross_entropy(logits.unsqueeze(0), target)

    # W_G: EVALUATE | DIFF | E returns loss tensor as y component; A not used in training step.
    loss.backward()

    # W_G: IMPLEMENT | DIFF | optimizer step would follow in full W_G loop.
    theta_norm = float(model.prompt.detach().norm().item())
    return float(loss.detach().item()), theta_norm


def discrete_acceptance_stub(report_ok):
    """
    W_G: EVALUATE | NONDIFF | A(y, g) on boolean tests — no backward.

    CoT: Production agents use pytest or harness A; stub shows autodiff stop.
    """
    return 1 if report_ok else 0


if __name__ == "__main__":
    # Smoke: full DIFF path runs without OPENAI_API_KEY.
    loss_val, norm = run_training_step()
    print("loss", loss_val, "prompt_norm", norm)
    print("A(stub)", discrete_acceptance_stub(True))