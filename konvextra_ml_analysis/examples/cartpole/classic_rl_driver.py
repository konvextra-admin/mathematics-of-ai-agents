"""
CartPole W_G agent: classic REINFORCE (trusted gradient IMPLEMENT).

INGRESS: run_classic_rl(...) -> (status, c)
status in SUCCESS, FAILURE
"""

import os
import sys

_DIR = os.path.dirname(os.path.abspath(__file__))
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)

import torch
import torch.optim as optim

from shared_policy import LinearSoftmaxPolicy, THETA_DIM
from shared_rollout import (
    make_env,
    roll_episode,
    evaluate_policy,
    accept_y,
    A_THRESHOLD,
)

TERMINALS = ("SUCCESS", "FAILURE")
DEFAULT_MAX_EPISODES = 2000
DEFAULT_EVAL_EVERY = 50
DEFAULT_EVAL_EPISODES = 20
DEFAULT_SOLVE_EVAL_EPISODES = 100
DEFAULT_LR = 0.01
GAMMA = 1.0


def compute_returns(rewards, gamma):
    # CoT: Monte Carlo returns G_t for each timestep in the episode.
    out = []
    running = 0.0
    for reward in reversed(rewards):
        running = float(reward) + gamma * running
        out.insert(0, running)
    return out


def reinforce_update(policy, optimizer, states, actions, rewards):
    """
    W_G: IMPLEMENT | DIFF | I(x_t, p_t) one REINFORCE step on episode batch.
    """
    returns = compute_returns(rewards, GAMMA)
    if len(returns) == 0:
        return 0.0
    tensor_returns = torch.tensor(returns, dtype=torch.float32)
    if len(tensor_returns) > 1:
        tensor_returns = (tensor_returns - tensor_returns.mean()) / (
            tensor_returns.std() + 1e-8
        )
    optimizer.zero_grad()
    loss_terms = []
    for obs, action, g_t in zip(states, actions, tensor_returns):
        log_p = policy.log_prob_of_action(obs, action)
        loss_terms.append(-log_p * g_t)
    if not loss_terms:
        return 0.0
    loss_sum = torch.stack(loss_terms).sum()
    loss_sum.backward()
    optimizer.step()
    return float(loss_sum.detach().item())


def update_history(history, episode, mean_ret):
    # W_G: U(h_t, ...) — keep short log for introspection.
    history.append({"episode": episode, "mean_return": mean_ret})
    if len(history) > 20:
        history.pop(0)
    return history


def run_classic_rl(
    seed=0,
    max_episodes=DEFAULT_MAX_EPISODES,
    eval_every=DEFAULT_EVAL_EVERY,
    deps=None,
):
    """
    CoT: Macro loop PLAN (rollout) -> IMPLEMENT (REINFORCE) -> periodic EVALUATE.
    """
    torch.manual_seed(seed)
    policy = LinearSoftmaxPolicy(seed=seed)
    optimizer = optim.Adam(policy.parameters(), lr=DEFAULT_LR)
    env = make_env()

    c = {
        "goal": "CartPole-v1 maximize return",
        "theta": policy.theta_vector(),
        "theta_star": policy.theta_vector(),
        "best_mean_return": 0.0,
        "episode": 0,
        "last_y": None,
        "history": [],
    }

    state = "PLAN"
    status = "FAILURE"

    for episode in range(1, max_episodes + 1):
        c["episode"] = episode

        # W_G: PLAN | P_plan samples trajectory via pi_theta.
        ep_seed = seed + episode
        states, actions, rewards, _total = roll_episode(env, policy, seed=ep_seed)

        # W_G: IMPLEMENT | DIFF | REINFORCE.
        reinforce_update(policy, optimizer, states, actions, rewards)
        c["theta"] = policy.theta_vector()

        if episode % eval_every != 0 and episode != max_episodes:
            continue

        # W_G: EVALUATE | E_trusted.
        y = evaluate_policy(policy, n_episodes=DEFAULT_EVAL_EPISODES, base_seed=seed + 10000)
        c["last_y"] = y
        c["history"] = update_history(c["history"], episode, y["mean_return"])
        if y["mean_return"] > c["best_mean_return"]:
            c["best_mean_return"] = y["mean_return"]
            c["theta_star"] = policy.theta_vector()

        # Stronger A check with more episodes before SUCCESS.
        y_solve = evaluate_policy(
            policy, n_episodes=DEFAULT_SOLVE_EVAL_EPISODES, base_seed=seed + 20000
        )
        if accept_y(y_solve, A_THRESHOLD):
            c["last_y"] = y_solve
            status = "SUCCESS"
            state = "SUCCESS"
            c["terminal_state"] = state
            break

        state = "PLAN"

    env.close()
    if status != "SUCCESS":
        status = "FAILURE"
        state = "FAILURE"

    c["terminal_state"] = state
    return status, c


if __name__ == "__main__":
    final_status, context = run_classic_rl(seed=0, max_episodes=1500, eval_every=50)
    mean_ret = 0.0
    if context.get("last_y"):
        mean_ret = context["last_y"].get("mean_return", 0.0)
    print("status", final_status, "mean_return", mean_ret, "theta_dim", THETA_DIM)