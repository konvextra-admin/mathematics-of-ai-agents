"""Minimal tool T: check path exists (sample-agent-tree)."""


def tool_core(x, env=None):
    # Trusted observation for worker Δ — does not set control state.
    path = x.get("path", "")
    exists = bool(path)
    try:
        import os

        exists = os.path.isfile(path)
    except OSError:
        exists = False
    return {"ok": exists, "path": path}