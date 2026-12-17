---
name: formalize-tool
description: Rewrites a tool specification (markdown or Python) into a Konvextra formal tool model with X, O, Omega, side effects, worker Delta integration, and annotated reference implementation. Use with /formalize-tool when formalizing a tool, read_document pattern, or T X Omega O mapping.
disable-model-invocation: true
---

# formalize-tool

Transforms a **tool markdown spec** or **`.py` tool module** into **`<stem>-formalized.md`** beside the input.

Model: [KONVEXTRA_AGENTS.md](../../../KONVEXTRA_AGENTS.md) §5–9. References: [reference.md](reference.md), [formalize_sdk_agents/](../../../formalize_sdk_agents/).

## Invocation

```text
/formalize-tool <path/to/tool.md or tool.py> [optional-output-filename.md]
```

- Default output: `<stem>-formalized.md` next to input.
- Read the full input before writing.
- Do not commit unless the user asks.

## Workflow progress

```text
- [ ] A. Ingest tool spec or Python module
- [ ] B. Build formal tool spec (X, O, Omega, side effects)
- [ ] C. Write source component mapping + worker integration
- [ ] D. HiTL — user chooses LangChain or Strands (mandatory before code)
- [ ] E. Write annotated reference (T + apply_tool_result)
- [ ] F. Write <stem>-formalized.md using output template
```

---

## Phase A — Ingest and normalize

**Markdown:** Parse tool name, description, inputs, outputs, errors, examples, side-effect notes.

**Python:** Parse the public callable (function or class method): parameters, return paths, exceptions, I/O, network, global mutation.

Label:

- **Pure observation:** read-only, ω unchanged (simplified).
- **Mutating:** ω′ ≠ ω—document what changes.
- **Anti-pattern:** mutates worker `state` or `context` control fields—move to worker Δ in formalization.

---

## Phase B — Formal tool specification

Use [tool-model.md](../../../formalize_sdk_agents/reference/tool-model.md).

Produce:

1. **Signature** — `T : X → O` or `T : X × Ω → O × Ω′`.
2. **Input table X** — fields, constraints, authorization notes.
3. **Outcome table O** — success and failure variants (explicit `ok` or tagged unions in prose).
4. **Side effects on Ω** — read/write matrix.
5. **Mermaid** diagram: X, Ω, T, O, Ω′.

Rules:

- Tool returns **O only**; worker applies **Δ** from observations.
- Empty successful read must remain distinguishable from failure.
- Nondeterminism (network, races)—document under Gaps.

Map source sections with [tool-component-map.md](../../../formalize_sdk_agents/reference/tool-component-map.md).

---

## Phase C — Mapping and worker integration

**Source component mapping** — each heading or function region → X, O, or Ω.

**Worker integration:**

- Define `authorized(x, q, c)` ⊆ X for the exemplar task (path allowlist, record id, etc.).
- **Δ integration table:** worker states, `TOOL_RESULT` events, guards on `o`, next state.

---

## Phase D — Human-in-the-loop framework gate (mandatory)

**Stop before Reference implementation.**

Use **AskQuestion**:

- **Title:** Implementation framework
- **Question:** Which SDK should the annotated worker + tool call use?
- **Options:**
  - **LangChain (Recommended)** — structured tool call proposals; worker wraps `T`.
  - **Strands** — `Agent` proposes tool args; worker authorizes and invokes `T` ([AI_AGENT_HARNESS.md §5](../../../AI_AGENT_HARNESS.md)).

Record choice in **Provenance**.

---

## Phase E — Annotated reference implementation

### Code style (required)

- **No nested functions**.
- **No type hints** on authored driver/tool wrappers (plain dict outcomes OK).
- **CoT comments** in `T` and `apply_tool_result`.

### Core pattern (both frameworks)

```python
def read_document(path):
    # T: return outcome O; never assign worker state here.
    try:
        text = open(path, encoding="utf-8").read()
        return {"ok": True, "text": text}
    except OSError:
        return {"ok": False, "text": None}


def authorized_read(path, allowed_path):
    # Policy slice of X before T runs.
    return path == allowed_path


def apply_tool_result(state, context, outcome):
    # Worker Δ branch from KONVEXTRA §5 exemplar.
    if not outcome["ok"]:
        return "FAILURE", context
    context["text"] = outcome["text"]
    return "SUMMARIZE", context
```

### LangChain

Show `propose_tool_args` in a DECIDE state; worker checks `authorized_read` then calls `read_document`, then `apply_tool_result`.

### Strands

Same split: Strands proposes; trusted worker invokes `T` and Δ.

### Tool → code map

Table from formal rows to `read_document` / `apply_tool_result`.

### Non-goals

- Not registering `T` on the inner agent without authorization wrapper.
- Not a complete filesystem ACL model.

---

## Phase F — Write output file

Follow [output-template-tool.md](../../../formalize_sdk_agents/reference/output-template-tool.md).

Next: `/synthesize-tool <formalized.md> --framework langchain|strands` ([synthesize-tool](../../synthesize-tool/SKILL.md)).

Quality check:

- No control-state mutation inside `T`.
- O covers all exit paths from source.
- Authorization stated separately from T.

## Example

[sample_read_document_tool.py](../../../formalize_sdk_agents/examples/sample_read_document_tool.py) → [sample-tool-formalized.md](../../../formalize_sdk_agents/examples/sample-tool-formalized.md).

Optional markdown input: [sample-tool.md](../../../formalize_sdk_agents/examples/sample-tool.md).

Walkthrough: [TOOL_CONVERT_EXAMPLE.md](../../../formalize_sdk_agents/TOOL_CONVERT_EXAMPLE.md). All components: [COMPONENTS.md](../../../formalize_sdk_agents/COMPONENTS.md).

## Quick reference

| Symbol | Role |
|--------|------|
| X | Tool arguments |
| O | Outcome payload + ok/fail |
| Ω | External env before/after |
| Δ | Worker uses O in transitions |
| A_allowed | Policy before T executes |