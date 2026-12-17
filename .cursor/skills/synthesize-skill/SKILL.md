---
name: synthesize-skill
description: Implements a formalized skill markdown file into LangChain or Strands Python with run_skill ingress, terminal egress, and a synthesis manifest. Use with /synthesize-skill, --framework langchain or strands, and paths ending in -formalized.md from formalize-skill.
disable-model-invocation: true
---

# synthesize-skill

Reads **only** `*-formalized.md` (output of [formalize-skill](../../formalize-skill/SKILL.md)) and writes:

- `<stem>-synthesized.py`
- `<stem>-synthesis.md`

References: [reference.md](reference.md), [synthesize_sdk_agents/](../../../synthesize_sdk_agents/).

## Invocation

```text
/synthesize-skill <path/to/stem-formalized.md> --framework langchain|strands|lc [--out-dir <dir>]
```

| Flag | Required | Meaning |
|------|----------|---------|
| `--framework` | **Yes** | `langchain`, `lc`, or `strands` (case-insensitive) |
| `--out-dir` | No | Directory for outputs; default = same as formalized file |

If `--framework` is missing, ask the user once—do not default.

## Validate input

Stop unless the file contains:

- `## EFSM specification` (or `### Tuple` with **K =**)
- `### Transition table`
- Terminals **F_K** documented

Otherwise direct user to `/formalize-skill` on the source skill.

## Workflow

```text
- [ ] A. Parse flags and validate formalized markdown
- [ ] B. Extract states, transitions, DECIDE states, context fields, gaps
- [ ] C. Map to agent-boundaries skill contract (run_skill ingress/egress)
- [ ] D. Generate -synthesized.py for --framework
- [ ] E. Write -synthesis.md manifest
- [ ] F. Cross-check manifest entrypoints vs .py functions
```

## Phase D — Generate Python

Follow [agent-boundaries.md](../../../synthesize_sdk_agents/reference/agent-boundaries.md):

- **`run_skill(...)`** — ingress; returns `(status, c)`
- **`delta(state, c, event)`** or inline branches mirroring transition table
- **DECIDE states only:** `propose_*` using [framework-patterns.md](../../../synthesize_sdk_agents/reference/framework-patterns.md)
- Deterministic states: scripts, validation guards—no LLM

**Code rules:** no nested functions; no type hints on application functions; CoT step comments in each function; pydantic only for structured proposal schemas.

Top-of-file block comment:

```text
# INGRESS: run_skill(task_input, ...)
# EGRESS: (status, c) with status in F_K
# FRAMEWORK: langchain|strands
# PARENT: worker W branches on status — does not live in this module
```

## Phase E — Manifest

Use [output-template-synthesis.md](../../../synthesize_sdk_agents/reference/output-template-synthesis.md). Include wiring snippet for parent **W**.

## Example

[sample-skill-formalized.md](../../../formalize_sdk_agents/examples/sample-skill-formalized.md) → [sample-skill-synthesized.py](../../../synthesize_sdk_agents/examples/sample-skill-synthesized.py) + [sample-skill-synthesis.md](../../../synthesize_sdk_agents/examples/sample-skill-synthesis.md).

Walkthrough: [SYNTHESIS_CONVERT_EXAMPLE.md](../../../synthesize_sdk_agents/SYNTHESIS_CONVERT_EXAMPLE.md).