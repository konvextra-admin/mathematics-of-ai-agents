---
name: mini-skill
description: Minimal skill used by sample-agent-tree driver (validate path then hand off).
---

# mini-skill

## Workflow

1. Confirm `path` exists on disk (executable check).
2. Set `ready` flag in context when file is readable.
3. Return SUCCESS only when `ready`; otherwise FAILURE.

## Success criteria

- File exists and `os.path.isfile(path)` is true.