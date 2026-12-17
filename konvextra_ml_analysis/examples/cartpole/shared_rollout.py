"""
Trusted rollouts and E(x,g) -> y for CartPole. Uses T_env via gymnasium.
"""

import gymnasium as gym
import numpy as np

from shared_policy import LinearSoftmaxPolicy

A_THRESHOLD = 475.0
ENV_ID = "CartPole-v1"


def make_env(seed=None):
    env = gym.make(ENV_ID)
    return env


def roll_episode(env, policy, seed=None):
    """
    CoT: one trajectory under pi_theta for REINFORCE PLAN/IMPLEMENT data.
    Returns states, actions, rewards, total_return.
    """
    if seed is not None:
        obs, _info = env.reset(seed=seed)
    else:
        obs, _info = env.reset()
    states = []
    actions = []
    rewards = []
    total = 0.0
    terminated = False
    truncated = False
    while not (terminated or truncated):
        states.append(np.array(obs, dtype=np.float32))
        action, _log_p = policy.sample_action(obs)
        actions.append(action)
        obs, reward, terminated, truncated, _info = env.step(action)
        rewards.append(float(reward))
        total += float(reward)
    return states, actions, rewards, total


def evaluate_policy(policy, n_episodes=20, base_seed=0):
    """
    W_G: EVALUATE | E_trusted | E(x,g) -> y via T_env rollouts.
    """
    env = make_env()
    returns = []
    for ep in range(n_episodes):
        seed = base_seed + ep if base_seed is not None else None
        _s, _a, _r, total = roll_episode(env, policy, seed=seed)
        returns.append(total)
    env.close()
    arr = np.array(returns, dtype=np.float64)
    y = {
        "mean_return": float(arr.mean()),
        "std_return": float(arr.std()) if len(arr) > 1 else 0.0,
        "episodes_run": int(n_episodes),
    }
    return y


def accept_y(y, threshold=A_THRESHOLD):
    """
    W_G: A(y,g) in {0,1} — Gymnasium-style solve on mean return.
    """
    if y is None:
        return 0
    if y.get("mean_return", 0.0) >= threshold:
        return 1
    return 0