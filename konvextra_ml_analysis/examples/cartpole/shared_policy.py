"""
Linear softmax policy for CartPole-v1. x_t = theta in R^10.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F

OBS_DIM = 4
NUM_ACTIONS = 2
THETA_DIM = OBS_DIM * NUM_ACTIONS + NUM_ACTIONS


class LinearSoftmaxPolicy(nn.Module):
    """
    pi_theta(a|s) = softmax(W s + b). W is 2x4 row-major in theta[0:8].
    """

    def __init__(self, seed=None):
        super().__init__()
        # CoT: single Parameter vector is the ML artifact x_t = theta.
        generator = None
        if seed is not None:
            generator = torch.Generator()
            generator.manual_seed(int(seed))
        init = torch.zeros(THETA_DIM)
        if generator is not None:
            init = torch.randn(THETA_DIM, generator=generator) * 0.01
        self.theta = nn.Parameter(init)

    def logits_from_state(self, state_tensor):
        # Step 1: unpack theta into W and b.
        flat = self.theta
        weight = flat[: OBS_DIM * NUM_ACTIONS].view(NUM_ACTIONS, OBS_DIM)
        bias = flat[OBS_DIM * NUM_ACTIONS :]
        # Step 2: linear scores for each action.
        return weight.matmul(state_tensor) + bias

    def action_logits(self, obs):
        state = torch.as_tensor(obs, dtype=torch.float32)
        return self.logits_from_state(state)

    def sample_action(self, obs):
        # CoT: PLAN rollout uses stochastic policy sample (NONDIFF in discrete sense).
        logits = self.action_logits(obs)
        probs = F.softmax(logits, dim=-1)
        dist = torch.distributions.Categorical(probs)
        action = dist.sample()
        log_prob = dist.log_prob(action)
        return int(action.item()), log_prob

    def log_prob_of_action(self, obs, action_index):
        logits = self.action_logits(obs)
        log_probs = F.log_softmax(logits, dim=-1)
        return log_probs[int(action_index)]

    def theta_vector(self):
        return self.theta.detach().cpu().numpy().tolist()

    def load_theta_vector(self, values):
        """
        W_G: IMPLEMENT | weight_space assigns x_t (trusted parse + copy).
        """
        if len(values) != THETA_DIM:
            raise ValueError("theta must have length %d" % THETA_DIM)
        tensor = torch.tensor(values, dtype=torch.float32)
        if torch.isnan(tensor).any() or torch.isinf(tensor).any():
            raise ValueError("theta contains non-finite values")
        if float(tensor.abs().max()) > 50.0:
            raise ValueError("theta magnitude out of safe range")
        with torch.no_grad():
            self.theta.copy_(tensor)


def validate_theta_list(values):
    """
    CoT: fail closed before IMPLEMENT loads LLM-proposed weights.
    """
    if values is None or len(values) != THETA_DIM:
        return False, "wrong length"
    for v in values:
        if not isinstance(v, (int, float)):
            return False, "non-numeric entry"
        if v != v or abs(v) > 50.0:
            return False, "nan or huge magnitude"
    return True, "ok"