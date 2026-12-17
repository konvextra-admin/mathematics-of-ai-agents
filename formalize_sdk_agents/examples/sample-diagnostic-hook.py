#!/usr/bin/env python3
"""Illustrative Cursor postToolUse hook — records diagnostics on shell failure."""

import json
import sys
from datetime import datetime, timezone


def read_payload():
    # Cursor sends hook input JSON on stdin.
    raw = sys.stdin.read()
    if not raw.strip():
        return {}
    return json.loads(raw)


def should_record(event_name, tool_name, success):
    # Guard g: only failed shell-like tools after completion event.
    return (
        event_name == "postToolUse"
        and tool_name in ("Shell", "run_terminal_cmd")
        and success is False
    )


def record_diagnostic(message, payload):
    # Intervention I: append to local diagnostic log (side effect only).
    line = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "message": message,
        "tool": payload.get("tool_name"),
        "success": payload.get("success"),
    }
      # Example writes beside repo; production would use a configured path.
    with open("diagnostic-hook.log", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(line) + "\n")


def main():
    payload = read_payload()
    event_name = payload.get("hook_event_name", "postToolUse")
    tool_name = payload.get("tool_name", "")
    success = payload.get("success")

    if should_record(event_name, tool_name, success):
        record_diagnostic("Shell tool failed", payload)

    # Diagnostic hook: always continue; does not deny.
    print(json.dumps({"continue": True}))


if __name__ == "__main__":
    main()