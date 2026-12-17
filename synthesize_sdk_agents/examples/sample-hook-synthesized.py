"""
sample-diagnostic-hook — synthesized hook H.

INGRESS: on_event(event_id, state, c, observation)
EGRESS: {"continue": bool}
FRAMEWORK: plain Python (no LLM)
PARENT: worker W calls after postToolUse observation; hook does not assign W state.
"""

import json
from datetime import datetime, timezone


def should_act(event_id, state, c, observation):
    # Guard g from sample-hook-formalized.md.
    tool_name = observation.get("tool_name", "")
    success = observation.get("success")
    return (
        event_id == "postToolUse"
        and tool_name in ("Shell", "run_terminal_cmd")
        and success is False
    )


def run_intervention(observation):
    # Intervention I: append diagnostic log line.
    line = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "message": "Shell tool failed",
        "tool": observation.get("tool_name"),
        "success": observation.get("success"),
    }
    with open("diagnostic-hook.log", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(line) + "\n")


def on_event(event_id, state, c, observation):
    # Hook ingress/egress boundary for worker W.
    obs = observation if observation is not None else {}
    if should_act(event_id, state, c, obs):
        run_intervention(obs)
    return {"continue": True}


def cursor_main_stdin():
    # Optional Cursor adapter — read hook JSON from stdin.
    import sys
    raw = sys.stdin.read()
    payload = json.loads(raw) if raw.strip() else {}
    event_id = payload.get("hook_event_name", "postToolUse")
    obs = {
        "tool_name": payload.get("tool_name", ""),
        "success": payload.get("success"),
    }
    result = on_event(event_id, "ANY", {}, obs)
    print(json.dumps(result))