"""Write markdown report body to a path — tool T_write (outcome only)."""

import os


def tool_core(x, env=None):
    # Step 1: resolve target path under workspace when relative.
    path = x.get("path", "")
    body = x.get("body", "")
    base = (env or {}).get("workspace_root") or os.getcwd()
    full = path if os.path.isabs(path) else os.path.join(base, path)
    parent = os.path.dirname(full)
    try:
        if parent:
            os.makedirs(parent, exist_ok=True)
        encoded = body.encode("utf-8")
        with open(full, "wb") as handle:
            handle.write(encoded)
        return {"ok": True, "path": path, "bytes_written": len(encoded)}
    except OSError as exc:
        return {"ok": False, "path": path, "bytes_written": 0, "error": str(exc)}