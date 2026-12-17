# Agent ingest → Konvextra role map

Used in **Phase B** of [formalize-agent](../../.cursor/skills/formalize-agent/SKILL.md). Pair with discovery heuristics and [COMPONENTS.md](../COMPONENTS.md).

## Inventory columns

| Column | Meaning |
|--------|---------|
| Path | Repo-relative path |
| Role guess | skill \| hook \| tool \| mcp-server \| driver \| config \| other |
| Formalize input | Primary path passed to `/formalize-*` |
| Formalized | Sibling `*-formalized.md` if present |
| Synthesized | `*-synthesized.py` + `*-synthesis.md` if present |
| Bootstrap | yes \| no \| skip (user `--skip-bootstrap`) |

## Discovery heuristics

| Signal | Role | Primary formalize command |
|--------|------|------------------------------|
| `**/SKILL.md` under `.cursor/skills` or project skills | skill | `/formalize-skill <SKILL.md>` |
| `**/.claude/skills/**/SKILL.md` (user project tree, not this repo) | skill | `/formalize-skill <path>` |
| `.cursor/hooks.json` and referenced scripts | hook | `/formalize-hook hooks.json` |
| `@tool`, `StructuredTool`, `tool_core`, tool markdown spec | tool | `/formalize-tool <.py\|md>` |
| `mcp.json`, server README listing tools/resources | mcp-server | `/formalize-mcp-server <path>` |
| `create_agent`, `Agent(`, main `run_*` driver, `if __name__` entry | driver | Ingest only — maps to **W** states |
| JSON with `tasks[]`, `depends_on`, graph/DAG fields | config (orchestrator) | Maps to **G** vertices/edges |
| `*-synthesis.md` manifest | registry hint | Link synthesized module in agent registry |

## Explicit `--files` bundle

When the user passes a comma-separated list without `--root`:

1. Treat each path as one inventory row.
2. Concatenated content is **not** merged into one file; keep paths distinct.
3. If a single synthetic bundle file is provided, split on agreed markers only when the user labeled sections (`# FILE: path`); otherwise one row with role `bundle`.

## Driver → EFSM mapping (worker)

| Driver pattern | Typical W states |
|----------------|------------------|
| Linear `step1(); step2()` | INIT → STEP_A → STEP_B → SUCCESS |
| `while` / retry with bound | REPAIR → TEST → EVALUATE loop in C |
| `if tool_call` branches | DECIDE → AUTH → INVOKE_T → DELTA |
| `critique`, `revise`, `feedback`, `max_revisions`, `satisfied` | **goal_directed** W_G profile | Map CRITIQUE/REVISE to EVALUATE/PLAN macro; see [goal-directed-efsm.md](goal-directed-efsm.md) |
| benchmark metrics (RPS, latency, success rate) in driver | EVALUATE + **A(y,g)** | Vector **E(x)** with acceptance predicate |
| `while` replan until goal / budget | W_G EVALUATE branch | Require **A** ≠ model self-report |
| `run_skill` / import skill module | INVOKE_K → branch on SUCCESS/FAILURE |
| Hook registration at import | Document hook event points on Δ rows |

## Orchestrator config → G mapping

| Config field | G element |
|--------------|-----------|
| Task `id` | Vertex v ∈ V |
| `depends_on` | Edges (dep, v) |
| Runner exit code / status | Vertex completion predicate |
| Parallel rank / topo level | Scheduling hint (not an edge) |

## Component registry (agent formalized doc)

Required table linking **W** / **G** symbols to synthesized modules:

| Registry id | Component kind | Formalized | Synthesized module | Ingress symbol |
|-------------|----------------|------------|--------------------|----------------|
| K1 | skill | `...-formalized.md` | `...-synthesized.py` | `run_skill` |
| T1 | tool | ... | ... | `tool_core` / `make_*_tool` |
| H1 | hook | ... | ... | `on_event` |
| M1 | mcp-server | ... | ... | `McpClientGateway` |

Ingress names must match [agent-boundaries.md](../../synthesize_sdk_agents/reference/agent-boundaries.md).

## Bootstrap order

When artifacts are missing and bootstrap is allowed:

1. skill, tool, hook, mcp-server (any order within kind; document dependencies if hook references MCP)
2. Re-scan inventory before agent **Phase E**
3. Use same `--framework` for all `/synthesize-*` in one agent run

Do not bootstrap **agent** layer until every **required** registry row has synthesized modules (or is listed under **Gaps** as stub).