# Cursor hooks.json → hook component map

Use this table when building the **Hook component mapping** section of `*-formalized.md` (hooks). Map every hook entry and script branch to at least one row.

## hooks.json structure

| Config field | Formal component | Formalization notes |
|--------------|------------------|---------------------|
| `version` | Schema version | Documentation only |
| `hooks` (object key) | Event **e ∈ Σ** | Key name = Cursor event id (exact string) |
| Array of hook entries | Ordered list **I₁ ∘ I₂ ∘ …** | Same event: run order = array order |
| `command` | Implementation of **I** | Script path; stdin JSON = partial **(s, c, o)** view |
| `type` (`command` \| `prompt`) | Deterministic vs model-assisted **I** | Prompt hooks: document non-determinism risk |
| `matcher` | Pre-filter on **o** (regex) | Narrows when hook runs; **g** may still refine inside script |
| `timeout` | Resource bound | Timeout → fail-open or fail-closed per `failClosed` |
| `failClosed` | Fail policy | `true` → block guarded action on hook failure |
| `loop_limit` | Follow-up cap | Relevant for `stop` / `subagentStop` interventions |
| `prompt` | **I** via LLM | Extract implied guard from prompt text |

## Event → observation mapping

| hooks.json event key | Typical observation **o** for **g(s, c, o)** |
|----------------------|-----------------------------------------------|
| `preToolUse` | tool name, tool input JSON |
| `postToolUse` | tool name, input, output |
| `postToolUseFailure` | tool name, error |
| `beforeShellExecution` / `afterShellExecution` | shell command, cwd, exit code (after) |
| `beforeMCPExecution` / `afterMCPExecution` | server, tool, arguments, result (after) |
| `beforeReadFile` | path, tool type |
| `afterFileEdit` | paths, edit metadata |
| `beforeSubmitPrompt` | prompt content |
| `subagentStart` / `subagentStop` | subagent type, task description |
| `sessionStart` / `sessionEnd` | session ids, metadata |
| `stop` | completion reason |
| `afterAgentResponse` / `afterAgentThought` | model text (audit) |

## Script implementation mapping

| Script pattern | Maps to | Notes |
|----------------|---------|--------|
| `jq`/parse stdin fields | Fields of **o** and fragments of **c** | Document which stdin keys are trusted |
| `if … permission deny/allow` | **I** + implicit **g** | Extract explicit `g` in formal spec |
| `permission": "ask"` | **I** with user gate | Not a change to **S** |
| `updated_input` / `additional_context` | **c** update via host | Worker Δ still applies after tool completes |
| `exit 2` | Deny at enforcement event | Equivalent to deny JSON on gate events |
| Unconditional side effect (log) | **g ≡ 1** on matched events | Flag if matcher is too broad |
| No output / empty allow JSON | **I** = pass-through | Document fail-open default |

## Guard naming convention

Prefer `should_<verb>_<target>` predicates:

```text
should_deny_network_shell(event, s, c, o)
should_record_failed_test(event, s, c, o)
```

Document **(s, c)** fields the guard reads; if hook lacks state visibility, note **s** as `UNKNOWN` and list inferred parent states.

## Must-not-own-Δ checklist

| Signal in hook/script | Classification |
|-----------------------|----------------|
| Sets worker or agent "mode" in application state | **Gap** — belongs in Δ |
| Chooses next tool without permission API | **Gap** — use `preToolUse` / §9 only |
| Records audit on condition | Valid **I** with **g** |
| Blocks disallowed shell/MCP/tool | Valid enforcement **I** at gate events |

List violations in **Gaps and instruction-only risks** in formalized output.

## Relationship to tools and MCP

| Hook event | Relates to |
|------------|------------|
| `preToolUse`, `postToolUse*` | Generic **T** ([tool-model.md](tool-model.md)) |
| `beforeMCPExecution`, `afterMCPExecution` | **Cap(M)** calls ([mcp-model.md](mcp-model.md)) |
| `beforeShellExecution` | Shell as **T_shell** with X = command string |

Authorization overlap: hook deny should imply `a ∉ A_allowed` for that enforcement point ([KONVEXTRA_AGENTS.md](../../KONVEXTRA_AGENTS.md) §9).