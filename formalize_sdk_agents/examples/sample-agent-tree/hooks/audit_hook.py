#!/usr/bin/env python3
"""Diagnostic hook: records post-tool observation (sample-agent-tree exemplar)."""

import json
import sys


def main():
    payload = json.loads(sys.stdin.read() or "{}")
    # Intervention I: append-only audit line; does not choose worker state.
    line = {"event": "postToolUse", "tool": payload.get("tool_name", "")}
    sys.stderr.write(json.dumps(line) + "\n")
    print("{}")


if __name__ == "__main__":
    main()