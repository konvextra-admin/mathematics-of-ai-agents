"""
CartPole W_G agent: weight-space programming (LLM or stub writes theta).

INGRESS: run_weight_space(...) -> (status, c)
"""

import os
import sys
import random

_DIR = os.path.dirname(os.path.abspath(__file__))
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)

from pydantic import BaseModel, Field

from shared_policy import LinearSoftmaxPolicy, THETA_DIM, validate_theta_list
from shared_rollout import evaluate_policy, accept_y, A_THRESHOLD

TERMINALS = ("SUCCESS", "FAILURE")
DEFAULT_MAX_ITERS = 20
DEFAULT_EVAL_EPISODES = 20
DEFAULT_SOLVE_EVAL_EPISODES = 100
GOAL_TEXT = (
    "CartPole-v1: propose a length-10 weight vector theta for a linear softmax policy "
    "on 4-dim observations and 2 actions. Layout: 8 weights (2x4 row-major) then 2 biases. "
    "Maximize mean episode return. Keep each entry between -2 and 2."
)


class ThetaProposalModel(BaseModel):
    theta: list = Field(
        description="Exactly ten floats: linear softmax parameters for CartPole"
    )
    rationale: str = Field(description="Brief reason for this weight choice", default="")


def use_live_llm():
    return bool(os.environ.get("OPENAI_API_KEY"))


def propose_theta_stub(h_t, seed=0):
    """
    W_G: DECIDE | NONDIFF | stub P_plan when no API key.
    CoT: perturb previous theta or draw uniform to simulate opaque LLM proposal.
    """
    rng = random.Random(seed + h_t.get("iteration", 0))
    prior = h_t.get("theta")
    if prior and len(prior) == THETA_DIM:
        out = []
        for val in prior:
            out.append(val + rng.uniform(-0.3, 0.3))
        return out, "stub perturb"
    out = []
    for _ in range(THETA_DIM):
        out.append(rng.uniform(-0.5, 0.5))
    return out, "stub uniform"


def propose_theta_lc(goal_text, h_t):
    """
    W_G: DECIDE | NONDIFF | LangChain structured weight proposal.
    """
    from langchain_openai import ChatOpenAI

    model_name = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    model = ChatOpenAI(model=model_name, timeout=60, max_retries=0)
    planner = model.with_structured_output(ThetaProposalModel, method="json_schema", strict=True)
    last_y = h_t.get("last_y")
    y_summary = "none yet"
    if last_y:
        y_summary = "mean_return=%.2f std=%.2f" % (
            last_y.get("mean_return", 0.0),
            last_y.get("std_return", 0.0),
        )
    prompt = (
        goal_text
        + "\n\nPrevious theta: "
        + str(h_t.get("theta"))
        + "\nLast evaluation: "
        + y_summary
        + "\nReturn improved theta (length 10)."
    )
    out = planner.invoke(prompt)
    return list(out.theta), out.rationale or "llm"


def run_weight_space(
    seed=0,
    max_iters=DEFAULT_MAX_ITERS,
    eval_episodes=DEFAULT_EVAL_EPISODES,
    deps=None,
):
    """
    CoT: PLAN/DECIDE proposes theta -> IMPLEMENT load -> EVALUATE env -> Delta.
    """
    policy = LinearSoftmaxPolicy(seed=seed)
    c = {
        "goal": GOAL_TEXT,
        "theta": policy.theta_vector(),
        "theta_star": policy.theta_vector(),
        "best_mean_return": 0.0,
        "iteration": 0,
        "last_y": None,
        "history": [],
        "proposals": [],
    }

    status = "FAILURE"
    state = "PLAN"

    for it in range(1, max_iters + 1):
        c["iteration"] = it
        h_t = dict(c)

        # W_G: PLAN | DECIDE | NONDIFF — language model writes weight vector.
        if use_live_llm():
            try:
                proposed, note = propose_theta_lc(GOAL_TEXT, h_t)
            except Exception as err:
                proposed, note = propose_theta_stub(h_t, seed=seed)
                note = "llm failed: %s; %s" % (err, note)
        else:
            proposed, note = propose_theta_stub(h_t, seed=seed)

        ok, reason = validate_theta_list(proposed)
        if not ok:
            c["proposals"].append({"iter": it, "ok": False, "reason": reason})
            state = "PLAN"
            continue

        # W_G: IMPLEMENT | STOP_GRAD | assign x_t (not gradient step).
        policy.load_theta_vector(proposed)
        c["theta"] = policy.theta_vector()
        c["proposals"].append({"iter": it, "ok": True, "note": note})

        # W_G: EVALUATE | E_trusted.
        y = evaluate_policy(policy, n_episodes=eval_episodes, base_seed=seed + it * 100)
        c["last_y"] = y
        c["history"].append({"iter": it, "mean_return": y["mean_return"]})
        if y["mean_return"] > c["best_mean_return"]:
            c["best_mean_return"] = y["mean_return"]
            c["theta_star"] = policy.theta_vector()

        y_solve = evaluate_policy(
            policy, n_episodes=DEFAULT_SOLVE_EVAL_EPISODES, base_seed=seed + 50000 + it
        )
        if accept_y(y_solve, A_THRESHOLD):
            c["last_y"] = y_solve
            status = "SUCCESS"
            state = "SUCCESS"
            c["terminal_state"] = state
            break

        state = "PLAN"

    if status != "SUCCESS":
        status = "FAILURE"
        state = "FAILURE"

    c["terminal_state"] = state
    return status, c


if __name__ == "__main__":
    final_status, context = run_weight_space(seed=42, max_iters=30)
    mean_ret = 0.0
    if context.get("last_y"):
        mean_ret = context["last_y"].get("mean_return", 0.0)
    print("status", final_status, "mean_return", mean_ret, "best", context.get("best_mean_return"))