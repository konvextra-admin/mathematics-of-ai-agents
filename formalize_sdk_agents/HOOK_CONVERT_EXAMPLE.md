# Hook conversion example: Cursor hooks → Konvextra formalization → code

This document shows how a **Cursor hook** (`hooks.json` plus a command script) becomes a **formalized markdown** hook specification (guard + intervention) and how that maps to **executable structure** on a Konvextra **worker** **W**. The tone and pipeline mirror [SKILL_CONVERT_EXAMPLE.md](SKILL_CONVERT_EXAMPLE.md).

Abbreviated hook configs are for illustration; see [Cursor hook documentation](https://cursor.com/docs) and the create-hook skill for the live schema.

---

## 1. Introduction

Cursor **hooks** are event-triggered scripts (or prompt hooks) that receive JSON on stdin and may return JSON to **allow**, **deny**, or **augment** behavior. Konvextra models the same idea as a **guard** and an **intervention** that must not silently replace the worker’s transition function **Δ** ([KONVEXTRA_AGENTS.md §6](../KONVEXTRA_AGENTS.md)).

The project skill **`formalize-hook`** ([SKILL.md](../.cursor/skills/formalize-hook/SKILL.md)) bridges `hooks.json` + script prose and that formal layer. Output is a sibling **`<stem>-formalized.md`** (see [output-template-hook.md](reference/output-template-hook.md)).

This walkthrough covers two familiar patterns:

1. **Diagnostic hook** — record when tests fail (KONVEXTRA §6 `should_record` / `diagnostic_hook`).
2. **MCP gate hook** — Cursor `beforeMCPExecution` aligned with MCP permission policy ([MCP_CONVERT_EXAMPLE.md](MCP_CONVERT_EXAMPLE.md)).

---

## 2. Hook landscape (Cursor)

| Concept | Typical location | Konvextra-relevant pattern |
|---------|------------------|----------------------------|
| Hook registry | `.cursor/hooks.json` or `~/.cursor/hooks.json` | Maps **event** name → hook entries |
| Command hook | `.cursor/hooks/*.sh` / `.py` | **Intervention** **I**; stdin JSON = observation envelope |
| Matcher | `matcher` on entry | Narrows when **g** is even evaluated (not a substitute for **g**) |
| `failClosed` | hook entry flag | Failure mode when script crashes or times out |
| `beforeMCPExecution` | event key | Enforcement point before external MCP **call_tool** |

**Recurring risk:** naming a callback `after_test` without a Boolean guard (KONVEXTRA §6 bad example). Formalization must state **event**, **g(s,c,o)**, and **I** explicitly.

---

## 3. Conversion pipeline (three layers)

Same layering as skills ([COMPONENTS.md §2](COMPONENTS.md#2-shared-three-layer-pipeline)):

```mermaid
flowchart LR
  subgraph layer1 [Config_layer]
    HooksJson["hooks.json"]
    Script["hook_script"]
  end
  subgraph layer2 [Formal_layer]
    Formalize["formalize-hook"]
    FormalMd["hooks-formalized.md"]
  end
  subgraph layer3 [Executable_layer]
    ShouldAct["should_act_event_state_c_o"]
    RunHook["run_hook_I"]
    Worker["Worker_loop_W"]
  end
  HooksJson --> Formalize
  Script --> Formalize
  Formalize --> FormalMd
  FormalMd --> ShouldAct
  FormalMd --> RunHook
  ShouldAct --> Worker
  RunHook --> Worker
```

| Layer | Artifact | What it gives you |
|-------|----------|-------------------|
| 1 — Config | `hooks.json` + script | When Cursor fires the hook; imperative allow/deny logic |
| 2 — Formal | `*-formalized.md` | Event id, guard table, intervention, fail-open/closed, attachment point on **W** |
| 3 — Executable | `should_act` + `run_hook` | Testable predicates; **Δ** unchanged unless hook is a documented deny gate |

In-repo exemplar (when present): [examples/sample-hook-formalized.md](examples/sample-hook-formalized.md).

---

## 4. Applying formalize-hook

```text
/formalize-hook path/to/hooks.json [path/to/hook-script]
```

Or attach **`@formalize-hook`** and supply paths in chat. Read every referenced script from `hooks.json`.

| Step | Agent action |
|------|----------------|
| A | Parse `hooks.json` (event, matcher, command/prompt, `failClosed`, timeout) |
| B | Formal hook spec: `event`, `g(s,c,o)`, **I**, failure mode |
| C | Hook component mapping ([hook-component-map.md](reference/hook-component-map.md)) |
| D | **Mandatory HiTL:** user picks **LangChain** or **Strands** if reference code includes worker **DECIDE** paths |
| E–F | Write **`<stem>-formalized.md`** beside the primary input |

---

## 5. Exemplar A: diagnostic hook on test failure

### Source: informal bad pattern (KONVEXTRA §6)

```python
def after_test(result):
    record_diagnostic("Tests failed")
```

If this runs after every test, it records failure even when tests pass.

### Formalized guard and intervention

```python
def should_record(event, state, result):
  # Guard g(s,c,o): eligible when event and state match and test failed.
  return (
    event == "TEST_COMPLETED"
    and state == "TEST"
    and result.passed is False
  )


def diagnostic_hook(event, state, result):
  # Intervention I: side effect only; does not assign state.
  if should_record(event, state, result):
    record_diagnostic("Tests failed")
```

### Mapping Cursor config → formal fields

Suppose the team later wraps the same policy as `postToolUse` when the tool is a test runner:

**`.cursor/hooks.json` (illustrative)**

```json
{
  "version": 1,
  "hooks": {
    "postToolUse": [
      {
        "command": ".cursor/hooks/record-test-failure.sh",
        "matcher": "Shell"
      }
    ]
  }
}
```

**`.cursor/hooks/record-test-failure.sh` (illustrative)**

```bash
#!/bin/bash
input=$(cat)
# Script parses stdin; formalization names which fields feed g(s,c,o).
tool_name=$(echo "$input" | jq -r '.tool_name // empty')
exit_code=$(echo "$input" | jq -r '.exit_code // empty')

if [[ "$tool_name" == "Shell" && "$exit_code" != "0" ]]; then
  echo '{"additional_context": "Diagnostic: test command failed."}'
  exit 0
fi
exit 0
```

| Source artifact | Formal field |
|-----------------|--------------|
| `postToolUse` key | `event = POST_TOOL_USE` (stable id in Σ or runtime bus) |
| `matcher: Shell` | Pre-filter; **g** still checks exit code and parent `state == TEST` |
| `additional_context` in stdout | **I**: augment context; not **Δ** |
| (missing) parent state in stdin | **Gap**: script alone may not know **s**; worker must pass `state` in envelope or fire hook from **Δ** after TEST transition |

### Formalization sketch (`diagnostic-hook-formalized.md` subset)

| Field | Value |
|-------|--------|
| **event** | `TEST_COMPLETED` (worker-native) or `POST_TOOL_USE` (Cursor mapping) |
| **g** | `event == TEST_COMPLETED ∧ s == TEST ∧ ¬result.passed` |
| **I** | `record_diagnostic(...)` or return `additional_context` |
| **Owns s′?** | No |
| **failure_mode** | N/A for pure diagnostic; use `failClosed: false` if mapped 1:1 to Cursor |

### Embedding on worker **W**

```mermaid
flowchart LR
  subgraph workerW [Worker_W]
    TEST[TEST_state] -->|run_tests| Obs[result_o]
    Obs --> Delta[Delta_next_state]
    Obs --> HookFire[fire_hooks]
  end
  subgraph hookH [Diagnostic_H]
    G{g_eq_1?}
    G -->|Yes| I[record_diagnostic]
    G -->|No| Skip[no_op]
  end
  HookFire --> G
  I --> Delta
  Skip --> Delta
```

**Guard principle:** **Δ** chooses `s′` from test outcome; the hook never sets `state = DONE` on failure ([KONVEXTRA §5 tool anti-pattern](../KONVEXTRA_AGENTS.md)).

### Reference code shape (worker loop)

```python
def worker_step(state, c, event, observation, hooks):
  # CoT: run hooks before/after Δ per documented attachment point.
  for hook in hooks:
    if hook.should_act(event, state, c, observation):
      hook.run(event, state, c, observation)
  # Δ is application-owned; hooks do not return next state here.
  return delta(state, c, event, observation)
```

---

## 6. Exemplar B: `beforeMCPExecution` MCP gate

When the agent is about to call an MCP tool, Cursor runs **`beforeMCPExecution`** hooks. Konvextra treats this as an **enforcement hook** at the MCP boundary—complementary to client-side `permitted_call` ([§8](../KONVEXTRA_AGENTS.md), [MCP_CONVERT_EXAMPLE.md](MCP_CONVERT_EXAMPLE.md)).

**`.cursor/hooks.json` (illustrative)**

```json
{
  "version": 1,
  "hooks": {
    "beforeMCPExecution": [
      {
        "command": ".cursor/hooks/mcp-read-only-gate.sh",
        "failClosed": true
      }
    ]
  }
}
```

**`.cursor/hooks/mcp-read-only-gate.sh` (illustrative)**

```bash
#!/bin/bash
input=$(cat)
tool=$(echo "$input" | jq -r '.tool_name // empty')

if echo "$tool" | grep -qi "delete"; then
  echo '{
    "permission": "deny",
    "user_message": "This task does not authorize delete operations.",
    "agent_message": "Hook denied MCP delete."
  }'
  exit 0
fi

echo '{ "permission": "allow" }'
exit 0
```

### Formalization sketch

| Field | Value |
|-------|--------|
| **event** | `BEFORE_MCP_EXECUTION` |
| **g** | `proposed_mcp_tool.name` matches delete pattern **and** task scope is read-only |
| **I** | Return deny JSON / block call |
| **Owns s′?** | **Explicit gate** — blocks effect; worker may transition to FAILURE via separate **Δ** on `DENIED` observation |
| **failure_mode** | `failClosed: true` → treat hook crash as deny |

**Cross-link:** The same task scope should appear in **`permitted_call`** inside the worker MCP client so behavior is consistent in and out of Cursor ([MCP_CONVERT_EXAMPLE.md §4](MCP_CONVERT_EXAMPLE.md#4-client-policy-permitted_call)).

```mermaid
flowchart LR
  Proposal[Model_proposes_MCP_call] --> CursorHook[beforeMCPExecution_H]
  CursorHook -->|allow| ClientPolicy[permitted_call]
  CursorHook -->|deny| Denied[DENIED_observation]
  ClientPolicy -->|yes| Call[call_tool]
  ClientPolicy -->|no| Denied
  Call --> Delta[Delta_W]
  Denied --> Delta
```

---

## 7. Hook vs skill vs tool (decision table)

| Signals in source | Konvextra role | Formalize with |
|-------------------|----------------|----------------|
| Multi-step workflow, SUCCESS/FAILURE, checklists | Sub-skill **K** | formalize-skill |
| Single callable, returns data / effects **Ω** | Tool **T** | formalize-tool |
| `hooks.json`, event callback, allow/deny JSON | Hook **H** | formalize-hook |
| `mcp.json`, `list_tools`, server capabilities | MCP **M** + client policy | formalize-mcp-server |
| `beforeMCPExecution` + delete deny | Hook **H** at MCP boundary | formalize-hook (link MCP policy doc) |

---

## 8. From formalized markdown to production

The `*-formalized.md` file is not a runtime. Production steps:

| Step | Action |
|------|--------|
| 1 | Unit-test **`should_act`** for pass, fail, and unrelated events |
| 2 | Document hook attachment order relative to **Δ** (before vs after observation) |
| 3 | For deny hooks, ensure **Δ** handles `DENIED` without double-applying **I** |
| 4 | Match Cursor `failClosed` to deployment failure mode |
| 5 | Security-critical hooks: verify all MCP/tool paths pass the enforcement point ([KONVEXTRA §6](../KONVEXTRA_AGENTS.md)) |

---

## 9. Further reading

| Document | Use |
|----------|-----|
| [KONVEXTRA_AGENTS.md §6](../KONVEXTRA_AGENTS.md) | Hook definition, diagnostic example |
| [COMPONENTS.md](COMPONENTS.md) | Composition on **W** |
| [MCP_CONVERT_EXAMPLE.md](MCP_CONVERT_EXAMPLE.md) | `beforeMCPExecution` + `permitted_call` |
| [reference/hook-model.md](reference/hook-model.md) | Guard / intervention symbols |
| [reference/hook-component-map.md](reference/hook-component-map.md) | `hooks.json` → formal fields |
| [.cursor/skills/formalize-hook/SKILL.md](../.cursor/skills/formalize-hook/SKILL.md) | Conversion workflow |

To formalize your project hooks:

```text
/formalize-hook .cursor/hooks.json .cursor/hooks/your-script.sh
```

Then implement `should_act` / `run_hook` and register firing points on your worker loop as in sections 5–6 above.