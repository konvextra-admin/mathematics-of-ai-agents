# Formalized hook set: sample-diagnostic-hook

## Provenance

| Field | Value |
|-------|--------|
| Source | `formalize_sdk_agents/examples/sample-hook.json`, `sample-diagnostic-hook.py` |
| Formalized | `formalize_sdk_agents/examples/sample-hook-formalized.md` |
| Date | 2025-12-17 |
| Implementation framework | Plain Python gateway (LangChain/Strands N/A for side-effect-only hook) |
| Model reference | [KONVEXTRA_AGENTS.md](../../KONVEXTRA_AGENTS.md) §6 |

## Informal summary

On `postToolUse`, when a shell-like tool reports failure, append a JSON line to `diagnostic-hook.log`. Always continue execution (non-blocking diagnostic). Does not choose the worker’s next control state.

## Hook specification

### Per-hook entries

| Hook id | Event e | Matcher | failClosed | Type | Script |
|---------|---------|---------|------------|------|--------|
| diag_shell_fail | postToolUse | Shell\|run_terminal_cmd | false (default) | command | sample-diagnostic-hook.py |

### Guard and intervention

```text
H = (E, g, I)
```

- **E:** `event = postToolUse`, `matcher ⊆ {Shell, run_terminal_cmd}`
- **g(event, s, c, o):** `event = postToolUse ∧ tool_name ∈ matcher ∧ success = false`
- **I:** append structured diagnostic to log file; no change to **s** (next state chosen by worker **Δ**)

### Guard predicate table

| Condition | Required value |
|-----------|----------------|
| hook_event_name | postToolUse |
| tool_name | Shell or run_terminal_cmd |
| success | false |

### Worker attachment

Fire **after** tool observation **o** is known; run **I** if **g** = 1; then worker continues **Δ** unchanged.

```mermaid
flowchart LR
  ToolDone[postToolUse_observation] --> G{g_true}
  G -->|yes| I[record_diagnostic]
  G -->|no| Continue[worker_continues]
  I --> Continue
```

## Component mapping

| Source | Formal role |
|--------|-------------|
| hooks.json event key | **E** |
| matcher string | guard on tool_name |
| command path | script implementing **g** and **I** |
| script should_record | **g** |
| script record_diagnostic | **I** |
| continue: true JSON stdout | non-deny hook |

## Gaps and risks

- Callback name `after_test` pattern avoided; guard is explicit in code.
- Log path is cwd-relative; not a production audit pipeline.

## Reference implementation

### Module: `sample-diagnostic-hook.py`

See [sample-diagnostic-hook.py](sample-diagnostic-hook.py). Worker-side registration sketch:

```python
def on_post_tool_use(state, c, observation):
    # After Δ receives observation; hook does not assign state.
    if should_record(observation.event, observation.tool_name, observation.success):
        record_diagnostic("Shell tool failed", observation.payload)
    # Worker Δ proceeds separately.
```

## Suggested next steps

1. Unit-test **g** with passing shell, failing shell, and wrong event.
2. Document fail-closed variant for `beforeMCPExecution`-style deny hooks separately.