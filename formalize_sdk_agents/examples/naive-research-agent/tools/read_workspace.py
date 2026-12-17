"""Read UTF-8 snippets from workspace paths — tool T_read (outcome only)."""

import os


def tool_core(x, env=None):
    # Step 1: normalize input list of relative or absolute paths.
    paths = x.get("paths") or []
    base = (env or {}).get("workspace_root") or os.getcwd()
    snippets = []
    errors = []
    for rel in paths:
        full = rel if os.path.isabs(rel) else os.path.join(base, rel)
        try:
            with open(full, encoding="utf-8") as handle:
                text = handle.read()
            snippets.append({"path": rel, "text": text})
        except OSError as exc:
            errors.append({"path": rel, "error": str(exc)})
    # Step 2: return structured outcome; worker Δ maps ok to transitions.
    ok = len(snippets) > 0 and len(errors) == 0
    return {"ok": ok, "snippets": snippets, "errors": errors}