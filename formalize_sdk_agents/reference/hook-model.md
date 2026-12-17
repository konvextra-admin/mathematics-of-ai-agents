# Hook model (Konvextra condensed)

Source of truth: [KONVEXTRA_AGENTS.md](../../KONVEXTRA_AGENTS.md) Section 6. This file is a working reference for formalizing Cursor hooks (`hooks.json` + scripts).

## Hook tuple (informal)

A hook is an **event-triggered conditional intervention**. It observes worker configuration and an observation; it may act as a side effect. It must **not** own the worker transition rule Δ unless an enclosing spec explicitly delegates control flow (rare and should be flagged as a gap).

| Role | Notation / name | Meaning |
|------|-----------------|---------|
| Event | `e ∈ Σ` | Cursor hook event name (e.g. `postToolUse`, `beforeShellExecution`) |
| Guard | `g : S × C × O → {0, 1}` | When 1, intervention is **eligible** for this firing |
| Observation | `o` | Payload from the triggering operation (tool result, shell command, file path, MCP args) |
| Intervention | `I` | Audit log, deny/allow, context injection, follow-up message—**side effect** |
| Fail policy | fail-open / fail-closed | Whether hook crash/timeout blocks the guarded action |

Exemplar guard: `should_record(event, state, result)` in KONVEXTRA §6 (`TEST_COMPLETED` ∧ `state == TEST` ∧ `result.passed is False`).

## Guard vs intervention

```text
eligible = g(s, c, o) = 1
if eligible:
    I(e, s, c, o)   # diagnostic, permission, additional_context, ...
# sₜ₊₁ still chosen only by Δ unless hook returns an explicit deny at an enforcement event
```

**Design rule:** Naming a callback `after_test` does not define `g`. Formalization must extract or infer an explicit predicate.

Hooks **must not** silently set `context["state"]` or otherwise implement Δ. Pair enforcement hooks with **§9** authorization: proposal ≠ permission.

## Events (Σ for hooks)

Map Cursor [hook events](https://cursor.com/docs/agent/hooks) to admissible firing points. Typical categories:

| Category | Example event ids | Typical `o` |
|----------|-------------------|-------------|
| Session | `sessionStart`, `sessionEnd` | Session metadata |
| Tool lifecycle | `preToolUse`, `postToolUse`, `postToolUseFailure` | Tool name, inputs, outputs |
| Shell | `beforeShellExecution`, `afterShellExecution` | Command string, exit code |
| MCP | `beforeMCPExecution`, `afterMCPExecution` | Server, tool, arguments |
| Files | `beforeReadFile`, `afterFileEdit` | Paths, edit summaries |
| Prompt | `beforeSubmitPrompt` | User prompt text |
| Agent / subagent | `subagentStart`, `subagentStop`, `stop`, `afterAgentResponse` | Types, messages |

Use stable event ids in guard tables and diagrams, matching `hooks.json` keys exactly.

## Intervention types (I)

| Intervention kind | Typical host event | Effect on worker |
|-------------------|-------------------|------------------|
| Allow / deny / ask | `preToolUse`, `beforeShellExecution`, `beforeMCPExecution`, `subagentStart` | May block action; **not** a state change in S |
| Rewrite input | `preToolUse` (`updated_input`) | Changes arguments before tool runs; Δ still applies after observation |
| Inject context | `postToolUse` (`additional_context`) | Enriches c; does not pick next s |
| Follow-up | `subagentStop`, `stop` (`followup_message`) | Scheduling hint; outer loop owns Δ |
| Audit only | Any | Log/metrics; no permission fields |

Document which fields the hook may return for each event (see create-hook skill: event output cheat sheet).

## Fail-open vs fail-closed

| Mode | When hook errors, times out, or returns invalid JSON |
|------|------------------------------------------------------|
| **Fail-open** (default) | Guarded action **proceeds**; intervention may be skipped |
| **Fail-closed** (`failClosed: true` in hooks.json) | Guarded action **blocked**; treat as deny at enforcement point |

Formalization should state the intended fail policy per hook entry and whether production requires fail-closed for safety.

Exit code convention (command hooks): `0` success; `2` block; other non-zero → fail-open unless `failClosed`.

## Relationship to EFSM

```mermaid
flowchart LR
  E[Event e] --> G{g(s,c,o)?}
  G -->|1| I[Intervention I]
  G -->|0| U[No hook effect]
  I --> U
  O[Observation o] --> G
  U --> D[Worker Δ chooses sₜ₊₁]
```

- **`HOOK_<name>`** may appear in Σ for traceability; firing does not replace `TOOL_RESULT` or `SCRIPT_OK` events that drive Δ.
- Multiple hooks on one event: document order as listed in `hooks.json` (sequential composition of I).

## Framework adapters (proposal only)

Outer worker or runtime owns Δ. Hooks attach at **enforcement points** before/after tools, shell, and MCP—aligned with [KONVEXTRA_AGENTS.md](../../KONVEXTRA_AGENTS.md) §9 `A_allowed(q, c)`.

- Predicate tests: unit-test `g` with passing/failing/unrelated events.
- Do not merge hook scripts into tool implementations; keep `T` outcome-only (§5).