---
name: formalize-hook
description: Rewrites Cursor hooks.json entries and referenced hook scripts into a Konvextra formal hook specification (event, guard, intervention) with mapping tables and annotated should_act/run_hook reference code. Use with /formalize-hook, when the user asks to formalize a hook, hook guard, or diagnostic callback.
disable-model-invocation: true
---

# formalize-hook

Transforms **`hooks.json`** (plus the **referenced script** it points at) into **`<stem>-formalized.md`** beside the primary input.

Model: [KONVEXTRA_AGENTS.md](../../../KONVEXTRA_AGENTS.md) §6. References: [reference.md](reference.md), [formalize_sdk_agents/](../../../formalize_sdk_agents/).

## Invocation

```text
/formalize-hook <path/to/hooks.json> [optional-output-filename.md]
/formalize-hook <path/to/hook-script.py> [--hooks path/to/hooks.json]
```

- Default output: same directory as the **script** if only script is given; else beside `hooks.json`, stem `*-formalized.md`.
- Always read `hooks.json` when the path is given; follow every `command` path and read that script completely.
- Do not commit unless the user asks.

## Workflow progress

```text
- [ ] A. Ingest hooks.json and referenced script(s)
- [ ] B. Build formal hook spec (E, g, I)
- [ ] C. Write hooks.json component mapping table
- [ ] D. HiTL — user chooses LangChain or Strands (mandatory before code)
- [ ] E. Write annotated reference (should_act + run_hook)
- [ ] F. Write <stem>-formalized.md using output template
```

---

## Phase A — Ingest and normalize

1. Parse `hooks.json` (`version`, event keys, hook entries: `command`, `type`, `matcher`, `timeout`, `failClosed`, `loop_limit`).
2. Read each referenced script (`.py`, `.sh`, etc.): stdin JSON protocol, stdout JSON, exit codes, unconditional side effects.
3. Label each behavior:
   - **Guard-eligible:** conditions before logging, recording, denying, or rewriting.
   - **Enforcement:** returns deny/permission JSON—note separately from diagnostic g.
   - **Instruction-only:** comments that do not correspond to tested predicates.

Record gaps where matcher exists but script has no equivalent guard.

---

## Phase B — Formal hook specification

Treat each hook entry as **H = (E, g, I)**. See [hook-model.md](../../../formalize_sdk_agents/reference/hook-model.md).

Produce in the output file:

1. **Tuple** — E (Cursor event + matcher), g in math and prose, I (side effects).
2. **Event and matcher table** — Cursor config → formal E id.
3. **Guard table** — rows are testable conditions on `(s, c, o)`; map script fields to s/c/o.
4. **Intervention table** — what runs when g=1; state whether worker Δ changes (default: no).
5. **Mermaid** flowchart: matcher → run script → g → I → continue.

Rules:

- **g is trusted code** (`should_act`), not the hook's filename or event name alone.
- Distinguish **matcher** (Cursor pre-filter) from **g** (precise predicate).
- **failClosed** is operational semantics when the hook process fails—not part of g.
- If stdout can **deny** an action, document as enforcement branch; g may still gate whether deny logic applies.

Use [hook-component-map.md](../../../formalize_sdk_agents/reference/hook-component-map.md) while labeling source lines.

---

## Phase C — Component mapping

Required table: every `hooks.json` field and major script block → E, g, or I. One row per hook entry if multiple hooks on the same event.

---

## Phase D — Human-in-the-loop framework gate (mandatory)

**Stop. Do not generate the Reference implementation section until the user chooses.**

Use **AskQuestion**:

- **Title:** Implementation framework
- **Question:** Which SDK should the annotated worker + hook integration use?
- **Options:**
  - **LangChain (Recommended)** — worker `invoke` for DECIDE; hooks as pure `should_act` / `run_hook`.
  - **Strands** — `Agent` for proposals; same hook functions called from worker driver ([AI_AGENT_HARNESS.md §5](../../../AI_AGENT_HARNESS.md)).

If the user already stated a framework in the same turn, still confirm with AskQuestion unless they explicitly skip the gate.

Record the choice in **Provenance**.

---

## Phase E — Annotated reference implementation

Generate **one** Python module suggestion embedded in the formalized markdown.

### Code style (required)

- **No nested functions** in the reference module.
- **No type hints** on functions you author (dataclass-like plain dicts are fine).
- **CoT reasoning in comments** inside `should_act` and `run_hook`.
- Required functions: **`should_act(event, state, observation)`** → bool (implements g); **`run_hook(event, state, observation)`** → None or effect result (implements I).

### LangChain pattern

After user selects LangChain, show worker loop that calls hooks around a deterministic transition, plus optional `propose` only in DECIDE states:

```python
def should_act(event, state, observation):
    # Guard g: mirror guard table row-by-row in comments.
    return (
        event == "TEST_COMPLETED"
        and state == "TEST"
        and observation.get("passed") is False
    )


def run_hook(event, state, observation):
    # Intervention I: only when should_act; does not pick next state.
    if not should_act(event, state, observation):
        return
    record_diagnostic("Tests failed", observation)


def on_event(worker_state, context, event, observation):
    # Cursor would invoke hook script here; worker Δ continues regardless.
    run_hook(event, worker_state, observation)
    return worker_state, context
```

Adapt event names to Cursor hook events (e.g. map `postToolUse` payload into `observation`).

### Strands pattern

Same `should_act` / `run_hook`; outer `run_worker` uses Strands `Agent` only in DECIDE states. Note hook calls are synchronous trusted code, not model calls.

### Guard → code map

Table linking each guard table row to branches in `should_act`.

### Non-goals (always include)

- Not a drop-in Cursor hook runner or JSON schema validator for all hook versions.
- Diagnostic hooks do not replace server-side or MCP authorization.
- Production requires stdin/stdout contract tests against Cursor hook docs.

---

## Phase F — Write output file

Follow [output-template-hook.md](../../../formalize_sdk_agents/reference/output-template-hook.md).

1. Provenance (hooks path, script path, framework)
2. Informal summary
3. Hook specification (tuple, tables, diagram)
4. hooks.json component mapping
5. Gaps and instruction-only risks
6. Reference implementation
7. Suggested next steps (guard unit tests, failClosed, timeout)

Next: `/synthesize-hook <formalized.md> --framework langchain|strands` ([synthesize-hook](../../synthesize-hook/SKILL.md)).

Quality check:

- Every hook entry in `hooks.json` has E, g, I coverage.
- At least one negative test case per guard row is named in the guard table.
- Enforcement vs diagnostic interventions are separated.

## Example

[sample-hook.json](../../../formalize_sdk_agents/examples/sample-hook.json) + [sample-diagnostic-hook.py](../../../formalize_sdk_agents/examples/sample-diagnostic-hook.py) → [sample-hook-formalized.md](../../../formalize_sdk_agents/examples/sample-hook-formalized.md).

Walkthrough: [HOOK_CONVERT_EXAMPLE.md](../../../formalize_sdk_agents/HOOK_CONVERT_EXAMPLE.md). All components: [COMPONENTS.md](../../../formalize_sdk_agents/COMPONENTS.md).

## Quick reference

| Formal | Cursor / script |
|--------|-----------------|
| E | `hooks.json` event key + matcher |
| g | `should_act` / script conditionals |
| I | log, file write, deny JSON, inject context |
| Matcher | Pre-filter, not a substitute for g |
| Δ | Worker transitions—hooks do not own unless enforce returns deny |