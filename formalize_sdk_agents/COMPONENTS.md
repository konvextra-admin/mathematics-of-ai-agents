# Konvextra components: skills, hooks, tools, and MCP

This overview compares four **component types** in the Konvextra agent model, documents the **shared three-layer formalization pipeline**, and shows how they compose inside a **worker** EFSM **W** (with optional sub-skill **K**). Theory: [KONVEXTRA_AGENTS.md](../KONVEXTRA_AGENTS.md). Runnable harness patterns: [AI_AGENT_HARNESS.md](../AI_AGENT_HARNESS.md).

Conversion narratives by component:

| Component | Conversion guide |
|-----------|------------------|
| Skill | [SKILL_CONVERT_EXAMPLE.md](SKILL_CONVERT_EXAMPLE.md), [CLAUDE_SKILL_EXAMPLE.md](CLAUDE_SKILL_EXAMPLE.md) (Claude procedure inputs) |
| Hook | [HOOK_CONVERT_EXAMPLE.md](HOOK_CONVERT_EXAMPLE.md) |
| Tool | [TOOL_CONVERT_EXAMPLE.md](TOOL_CONVERT_EXAMPLE.md) |
| MCP server | [MCP_CONVERT_EXAMPLE.md](MCP_CONVERT_EXAMPLE.md) |

---

## 1. Four component types (Konvextra roles)

| Component | Konvextra abstraction | Primary question it answers | Typical Cursor / repo input |
|-----------|----------------------|-----------------------------|------------------------------|
| **Skill K** | Sub-EFSM `K = (Sₖ, Cₖ, Σₖ, Δₖ, sₖ₀, Fₖ)` ([§7](../KONVEXTRA_AGENTS.md)) | What **procedure** does this reusable unit run, and when is it **SUCCESS** vs **FAILURE**? | `SKILL.md` (e.g. `.cursor/skills/.../SKILL.md`, your `.claude/skills/.../SKILL.md`, or [examples/claude-verified-change-skill.md](examples/claude-verified-change-skill.md)) |
| **Tool T** | Operation `T : X → O` or `T : X × Ω → O × Ω` ([§5](../KONVEXTRA_AGENTS.md)) | What **outcome** does this external call return, independent of the worker’s next state? | Tool markdown or `.py` module |
| **Hook H** | Guard `g(s,c,o)` + intervention **I** on an event ([§6](../KONVEXTRA_AGENTS.md)) | Given **(s,c,o)**, should a **side effect** run—and with what fail-open / fail-closed behavior? | `hooks.json` + referenced script |
| **MCP server M** | Capability set `Cap(M) = Tₘ ∪ Rₘ ∪ Pₘ` ([§8](../KONVEXTRA_AGENTS.md)) | What does the server **expose**, what does the model **see**, and what is **permitted** for this task? | Server README or `mcp.json` + tool list |

**Authorization** ([§9](../KONVEXTRA_AGENTS.md)): the model proposes; trusted policy chooses `A_allowed(q,c)`. Tools and MCP calls should pass through `permitted_call` (or equivalent) before dispatch—not only after the fact on the server.

### Relationship to worker transition **Δ**

| Component | Owns next control state **s′**? | Role in one worker step |
|-----------|--------------------------------|-------------------------|
| **Skill K** | Yes, inside **Δₖ**; returns terminal status to parent **W** | Invoked as a logical unit; parent **Δ** branches on `SUCCESS` / `FAILURE` |
| **Tool T** | **No** — returns observation **o** only | **Δ** consumes event `TOOL_RESULT` / failure and updates **c** |
| **Hook H** | **No** (default) — runs **I** if `g=1` | Fires on event boundary; diagnostic hooks record; **deny** hooks are explicit gates (document separately) |
| **MCP client + policy** | **No** — client returns **o** or `DENIED` | Discovery ≠ exposure ≠ permission; filter before `call_tool` |

Orchestrators ([§4](../KONVEXTRA_AGENTS.md)) schedule **workers** as DAG vertices. Tools, hooks, MCP, and skills live **inside** a vertex’s **W**, not as edges in **G**.

---

## 2. Shared pipeline (formalize + synthesize)

Every `formalize-*` skill follows the same layering as [SKILL_CONVERT_EXAMPLE.md §3](SKILL_CONVERT_EXAMPLE.md#3-conversion-pipeline-three-layers):

```mermaid
flowchart LR
  subgraph layer1 [Instruction_or_config_layer]
    In["SKILL.md / hooks.json / tool spec / mcp.json"]
  end
  subgraph layer2 [Formal_layer]
    Formalize["formalize-skill | formalize-hook | formalize-tool | formalize-mcp-server"]
    FormalMd["stem-formalized.md"]
  end
  subgraph layer3 [Executable_layer]
    Driver["Worker_driver_delta"]
    Boundary["Tool_T / Hook_H / MCP_policy / Sub_skill_K"]
    Adapter["LangChain_or_Strands_on_DECIDE_only"]
  end
  In --> Formalize --> FormalMd
  FormalMd --> Driver
  Driver --> Boundary
  Driver --> Adapter
```

| Layer | Artifact | What it gives you |
|-------|----------|-------------------|
| 1 — Instruction / config | Source file(s) | Human procedure, hook JSON, tool API, MCP manifest |
| 2 — Formal | `<stem>-formalized.md` | Konvextra spec + mapping tables + gaps + contract for code |
| 3 — Executable | Application-owned **Δ** + boundaries | Enforced guards; LLM only where labeled **DECIDE** |

The **informal summary** in each `*-formalized.md` bridges layer 1 prose and layer 2 symbols.

---

## 3. Formalize skills (project)

| Skill | Invocation | Primary input | Output | Reference |
|-------|------------|---------------|--------|-----------|
| [formalize-skill](../.cursor/skills/formalize-skill/SKILL.md) | `/formalize-skill <path>` | `SKILL.md` (or skill markdown) | `<stem>-formalized.md` | [efsm-model.md](reference/efsm-model.md), [skill-component-map.md](reference/skill-component-map.md), [output-template.md](reference/output-template.md) |
| [formalize-hook](../.cursor/skills/formalize-hook/SKILL.md) | `/formalize-hook` + `hooks.json` and script | Hook entry + referenced script | `<stem>-formalized.md` | [hook-model.md](reference/hook-model.md), [hook-component-map.md](reference/hook-component-map.md), [output-template-hook.md](reference/output-template-hook.md) |
| [formalize-tool](../.cursor/skills/formalize-tool/SKILL.md) | `/formalize-tool <path>` | Tool markdown or `.py` | `<stem>-formalized.md` | [tool-model.md](reference/tool-model.md), [tool-component-map.md](reference/tool-component-map.md), [output-template-tool.md](reference/output-template-tool.md) |
| [formalize-mcp-server](../.cursor/skills/formalize-mcp-server/SKILL.md) | `/formalize-mcp-server <path>` | MCP README or `mcp.json` | `<stem>-formalized.md` | [mcp-model.md](reference/mcp-model.md), [mcp-component-map.md](reference/mcp-component-map.md), [output-template-mcp.md](reference/output-template-mcp.md) |

All four use mandatory **HiTL** LangChain vs Strands before reference implementation code when the component sits on a worker **proposal** path ([AI_AGENT_HARNESS.md §5](../AI_AGENT_HARNESS.md)).

---

## 3b. Synthesis layer

After formalization, **`synthesize-*`** skills turn `*-formalized.md` into runnable modules. Framework is selected via **`--framework langchain|strands`** (not HiTL). Details: [synthesize_sdk_agents/README.md](../synthesize_sdk_agents/README.md), [SYNTHESIS_CONVERT_EXAMPLE.md](../synthesize_sdk_agents/SYNTHESIS_CONVERT_EXAMPLE.md).

```mermaid
flowchart LR
  FormalMd["stem-formalized.md"]
  Synth["synthesize-skill | hook | tool | mcp-server"]
  Py["stem-synthesized.py"]
  Manifest["stem-synthesis.md"]
  WorkerW["Worker_W_runtime"]
  FormalMd --> Synth --> Py
  Synth --> Manifest
  Py --> WorkerW
```

| Skill | Invocation | Input | Output |
|-------|------------|-------|--------|
| [synthesize-skill](../.cursor/skills/synthesize-skill/SKILL.md) | `/synthesize-skill <formalized.md> --framework ...` | `*-formalized.md` | `*-synthesized.py`, `*-synthesis.md` |
| [synthesize-hook](../.cursor/skills/synthesize-hook/SKILL.md) | `/synthesize-hook ...` | hook formalized | same pattern |
| [synthesize-tool](../.cursor/skills/synthesize-tool/SKILL.md) | `/synthesize-tool ...` | tool formalized | same pattern |
| [synthesize-mcp-server](../.cursor/skills/synthesize-mcp-server/SKILL.md) | `/synthesize-mcp-server ...` | MCP formalized | same pattern |

Optional `--out-dir` overrides default output directory. Ingress/egress contracts: [agent-boundaries.md](../synthesize_sdk_agents/reference/agent-boundaries.md).

---

## 3c. Agent assembly tier

Turn a **directory of agent code** (and/or explicit file list) into a wired Konvextra **worker W** and/or orchestrator **G** that references synthesized component modules.

| Skill | Invocation | Input | Output |
|-------|------------|-------|--------|
| [formalize-agent](../.cursor/skills/formalize-agent/SKILL.md) | `/formalize-agent --root …` | Agent tree + optional `--files` | `<stem>-agent-formalized.md` |
| [synthesize-agent](../.cursor/skills/synthesize-agent/SKILL.md) | `/synthesize-agent … --framework …` | `*-agent-formalized.md` | `*-agent-synthesized.py`, `*-agent-synthesis.md` |

When component `*-formalized.md` / `*-synthesized.py` files are missing, formalize-agent **bootstraps** by delegating to the eight component commands (same `--framework` for synthesize steps). Narrative: [AGENT_CONVERT_EXAMPLE.md](AGENT_CONVERT_EXAMPLE.md). Theory: [worker-orchestrator-model.md](reference/worker-orchestrator-model.md).

```mermaid
flowchart LR
  Tree[Agent_source_tree]
  Bootstrap[formalize_and_synthesize_components]
  FA[formalize_agent]
  AgentMd["stem-agent-formalized.md"]
  SA[synthesize_agent]
  AgentPy["stem-agent-synthesized.py"]
  Tree --> Bootstrap --> FA --> AgentMd --> SA --> AgentPy
```

---

## 4. Composition: worker **W** with tools, MCP, hooks, and skill **K**

```mermaid
flowchart TB
  subgraph orchestrator [Optional_orchestrator_G]
    V1[Vertex_W1]
    V2[Vertex_W2]
    V1 --> V2
  end
  subgraph workerW [Worker_W]
    direction TB
    s0[PLAN_DECIDE] -->|"proposal a"| Auth{a in A_allowed?}
    Auth -->|No| Fail[FAILURE]
    Auth -->|Yes| ExecTool[Invoke_T_or_MCP_client]
    ExecTool --> Obs[Observation_o_in_c]
    Obs --> Delta[Delta_s_prime_c_prime]
    Delta --> Gate[Invoke_optional_K]
    Gate -->|SUCCESS| Ok[SUCCESS]
    Gate -->|FAILURE| Fail
    subgraph hookPoints [Hook_enforcement_points]
      H1[beforeMCPExecution_H]
      H2[postToolUse_H]
      H3[TEST_COMPLETED_diagnostic_H]
    end
    H1 -.->|g=1 then I| ExecTool
    H2 -.->|g=1 then I| Delta
    H3 -.->|g=1 then I| Delta
  end
  subgraph external [External]
    MCP[MCP_server_M_Cap_M]
    Store[(Omega_files_DB)]
  end
  ExecTool --> MCP
  ExecTool --> Store
  V1 -.-> workerW
```

**Reading the diagram**

- **DECIDE** states call an LLM adapter with `P(s,c)`; proposals are **untrusted** until `A_allowed` / `permitted_call` passes.
- **T** and **MCP** return **o** (or denial); **Δ** alone advances **s**.
- **K** (e.g. [prove-it](SKILL_CONVERT_EXAMPLE.md#5-worker-exemplar-prove-it-sub-efsm-k)) runs before **W** reaches **SUCCESS** when the task requires verification.
- **H** observes `(s,c,o)` at runtime boundaries (Cursor hook events map to formal `event` + `g` + **I**; see [HOOK_CONVERT_EXAMPLE.md](HOOK_CONVERT_EXAMPLE.md)).
- **W_G** refinement (PLAN → IMPLEMENT → EVALUATE with **A** and **B**) lives **inside** a single worker vertex—not as orchestrator DAG edges. See [reference/goal-directed-efsm.md](reference/goal-directed-efsm.md), [GOAL_LOOP_CONVERT_EXAMPLE.md](GOAL_LOOP_CONVERT_EXAMPLE.md).

### End-to-end vignette (conceptual trace)

| Step | Component | Action |
|------|-----------|--------|
| 1 | **W** @ PLAN | Model proposes `read_record` via MCP |
| 2 | **H** `beforeMCPExecution` | Guard: task allows read-only; `permission: allow` or `deny` |
| 3 | **MCP policy** | `permitted_call(name, args)` vs task scope ([§8](../KONVEXTRA_AGENTS.md)) |
| 4 | **MCP** | `call_tool` → observation in **c** |
| 5 | **Δ** | Transition to SUMMARIZE (tool outcome did not set `state` inside the tool) |
| 6 | **K** prove-it | RUN_VERIFY → SUCCESS only with **VERIFY_PASS** |
| 7 | **H** diagnostic | On `TEST_COMPLETED` + fail, `record_diagnostic` ([§6](../KONVEXTRA_AGENTS.md)); **Δ** unchanged |

---

## 5. KONVEXTRA section index

| Topic | Section | Formalize skill |
|-------|---------|---------------|
| Worker EFSM, **Δ**, repair loop | §2 | formalize-skill (parent **W**) |
| Context **c**, **P(s,c)**, LLM view | §3 | All (especially DECIDE) |
| DAG + nested **W** | §4 | formalize-skill (orchestrator skills), formalize-agent |
| Full agent assembly | §2 + §4 | formalize-agent, synthesize-agent |
| Tools **T**, outcomes vs **Δ** | §5 | formalize-tool |
| Hooks **g**, **I** | §6 | formalize-hook |
| Skills **K** | §7 | formalize-skill |
| MCP **Cap(M)**, discovery vs permission | §8 | formalize-mcp-server |
| **A_allowed** | §9 | formalize-mcp-server, formalize-tool, worker dispatch |

---

## 6. Examples in this repo

| Kind | Sample input | Formalized exemplar |
|------|--------------|---------------------|
| Skill | [examples/sample-skill.md](examples/sample-skill.md) | [examples/sample-skill-formalized.md](examples/sample-skill-formalized.md) |
| Skill (Claude Code shape) | [examples/claude-verified-change-skill.md](examples/claude-verified-change-skill.md) | [examples/claude-verified-change-skill-formalized.md](examples/claude-verified-change-skill-formalized.md) |
| Hook | [examples/sample-hook.json](examples/sample-hook.json) | [examples/sample-hook-formalized.md](examples/sample-hook-formalized.md) |
| Tool | [examples/sample-tool.md](examples/sample-tool.md) | [examples/sample-tool-formalized.md](examples/sample-tool-formalized.md) |
| MCP | [examples/sample-mcp.md](examples/sample-mcp.md) | [examples/sample-mcp-formalized.md](examples/sample-mcp-formalized.md) |
| Agent (hybrid) | [examples/sample-agent-tree/](examples/sample-agent-tree/) | [examples/sample-agent-agent-formalized.md](examples/sample-agent-agent-formalized.md) |
| Naive research agent (worker) | [examples/naive-research-agent/](examples/naive-research-agent/) | [examples/naive-research-agent/naive-research-agent-agent-formalized.md](examples/naive-research-agent/naive-research-agent-agent-formalized.md) |

---

## 7. Production checklist (all components)

| Step | Action |
|------|--------|
| 1 | Implement **Δ** / `permitted_call` / `should_act` from formalized tables |
| 2 | One test per guard; include deny paths for tools and MCP |
| 3 | Keep LangChain/Strands on **DECIDE** only; no autonomous tool registry without per-call auth ([AI_AGENT_HARNESS.md §5–6](../AI_AGENT_HARNESS.md)) |
| 4 | Hooks: separate `should_act(...)` from **Δ** unless the hook is an explicit deny gate |
| 5 | MCP: server enforcement is necessary but not sufficient—client policy must match task scope |

Further reading: [COMMANDS.md](COMMANDS.md), [formalize_sdk_agents/README.md](README.md).