# How to formalize and synthesize agents with Konvextra

This guide is for anyone using **Cursor Agent** in this repository. The project skills under [`.cursor/skills/`](../.cursor/skills/) run the formalize/synthesize **workflow** (ten slash commands). They turn procedure markdown, hooks, tools, MCP configs, and agent code into **Konvextra formal specifications** (`*-formalized.md`) and, when you choose, into **LangChain or Strands** Python modules with wiring manifests.

**Inputs** include Cursor `.cursor/skills/.../SKILL.md`, Claude Code–style procedure files (see [CLAUDE_SKILL_EXAMPLE.md](CLAUDE_SKILL_EXAMPLE.md)—this repo does not install `.claude/skills/`), or any vendored skill markdown. The payoff is explicit workers and orchestrators (**W**, **G**), clear boundaries between tools and control flow (**Δ**), and artifacts you can review before production.

For the full mathematical theory, see [KONVEXTRA_AGENTS.md](../KONVEXTRA_AGENTS.md). For every slash command and flag, see [COMMANDS.md](COMMANDS.md).

---

## Konvextra model at a glance

Konvextra treats agents as composable pieces with distinct roles. You do not need to memorize the theory to start; use this map to know **what** you are formalizing.

| Concept | Symbol / form | What it is in your repo |
|---------|----------------|-------------------------|
| Worker | **W** = (S, C, Σ, Δ, s₀, F) | A driver loop or agent module with control states and transitions |
| Orchestrator | **G** = (V, E) (acyclic DAG) | Task graphs, `depends_on`, multi-step pipelines |
| Skill | **K** (sub-EFSM) | Procedure `SKILL.md` (Cursor, Claude Code shape, or vendored markdown) invoked by a parent worker |
| Tool | **T** : X → O | Python tools or specs that return **outcomes**, not next state |
| Hook | **g**, intervention **I** | `.cursor/hooks.json` entries and hook scripts on events |
| MCP server | **Cap(M)** | Server manifests, tool lists, client permission story |

**Deeper reading:** [COMPONENTS.md](COMPONENTS.md) (how the four component types compose inside **W**), [reference/worker-orchestrator-model.md](reference/worker-orchestrator-model.md) (classification worker vs orchestrator vs hybrid).

```mermaid
flowchart LR
  Source[Instruction_or_code]
  Formalize[formalize_star]
  FormalMd["stem-formalized.md"]
  Synthesize[synthesize_star]
  Artifacts["py_and_synthesis_md"]
  Source --> Formalize --> FormalMd --> Synthesize --> Artifacts
```

---

## Why formalize?

Formalization gives you a shared, checkable description of behavior before you rely on a model loop in production.

- **Named states and transitions** — **Δ** is explicit; retries and branches are guards and events, not buried in chat history.
- **Tools stay tools** — **T** returns observations; only **Δ** advances control state (see [TOOL_CONVERT_EXAMPLE.md](TOOL_CONVERT_EXAMPLE.md)).
- **DECIDE vs deterministic** — LLM calls live at labeled states; everything else can be tested without an API.
- **Synthesis manifests** — `*-synthesis.md` documents ingress/egress so a parent **W** wires modules without guessing.
- **Agent registry** — `/formalize-agent` links a whole tree to formal **W** and/or **G** plus component modules.

### When you skip formalization

Informal agent loops still ship, but failure modes are easy to miss: wrong step order, reporting done without meeting acceptance criteria, tools that mutate worker state, or MCP exposure without per-call permission. For scoped examples and analysis, read [PROBLEM_WITH_AGENTS.md](../PROBLEM_WITH_AGENTS.md). For harness-shaped failures (adapters, replay, races), see [AI_AGENT_HARNESS.md](../AI_AGENT_HARNESS.md) (especially §5–6).

---

## Goal-directed refinement loops (W_G)

Agents that **plan, implement, evaluate, and replan** are modeled as goal-directed workers **W_G** with explicit **G**, evaluation **E**, acceptance **A**, and budget **B**. The same control label (e.g. PLAN) can recur with different context—iterative search over artifacts, not guaranteed optimization descent. The same skeleton also generalizes evolutionary search and meta-learning (gradient and black-box outer loops) as choices of **P**, **I**, and context on PLAN / IMPLEMENT / EVALUATE.

- Theory: [KONVEXTRA_AGENTS.md](../KONVEXTRA_AGENTS.md) (Goal-directed workers), [reference/goal-directed-efsm.md](reference/goal-directed-efsm.md), [konvextra_ml_analysis](../konvextra_ml_analysis/README.md) (ML / RL as **W_G**; separate from the formalize pipeline)
- Examples: [GOAL_LOOP_CONVERT_EXAMPLE.md](GOAL_LOOP_CONVERT_EXAMPLE.md), [naive-research-agent](examples/naive-research-agent/)

Use `/formalize-agent` or `/formalize-skill`; include the **W_G** section in the formalized markdown when the source matches.

---

## Prerequisites

1. Open this repo in **Cursor** and use **Agent** chat.
2. Invoke **component-specific** slash commands (there is **no** umbrella `/formalize`). Full list: [COMMANDS.md](COMMANDS.md).
3. Optional: [`.cursor/hooks.json`](../.cursor/hooks.json) runs [konvextra-slash-command.py](../.cursor/hooks/konvextra-slash-command.py) on prompt submit so typing `/formalize-skill` or similar injects the matching skill checklist — see [HOOKS.md](HOOKS.md).

Synthesis step requires `--framework langchain|strands` (aliases `lc`). Details: [synthesize_sdk_agents/README.md](../synthesize_sdk_agents/README.md).

---

## Step-by-step: one component (skill, tool, or MCP server)

Use the same pattern for **skill**, **tool**, and **mcp-server**; hooks follow the next section.

1. **Choose the component type** using [COMPONENTS.md §1](COMPONENTS.md) (what question does this artifact answer?).
2. **Formalize** — in Agent chat, run the matching command with your source path, for example:
   - `/formalize-skill path/to/SKILL.md` (Cursor, Claude-style fixture, or [claude-verified-change-skill.md](examples/claude-verified-change-skill.md))
   - `/formalize-tool path/to/tool.py`
   - `/formalize-mcp-server path/to/mcp.json`
3. **Review** the output file `<stem>-formalized.md` next to your input. It should include mapping tables, formal tuples, and a **Gaps** section for instruction-only prose.
4. **HiTL (formalize only)** — if the agent asks, choose **LangChain** or **Strands** before any reference implementation block is written into the formalized markdown ([AI_AGENT_HARNESS.md §5](../AI_AGENT_HARNESS.md)).
5. **Synthesize** — run `/synthesize-{component} path/to/stem-formalized.md --framework langchain` (or `strands`).
6. **Integrate** — use `*-synthesized.py` and read `*-synthesis.md`. Wire through contracts in [agent-boundaries.md](../synthesize_sdk_agents/reference/agent-boundaries.md). The parent worker calls `run_skill`, `tool_core`, or MCP gateway entrypoints; it does not hide control flow inside tools.

### What you get

| Stage | Artifacts | What you can do |
|-------|-----------|-----------------|
| Formalize | `*-formalized.md` | Review spec with teammates, trace gaps, align with Konvextra theory |
| Synthesize | `*-synthesized.py`, `*-synthesis.md` | Import into **W**, unit-test guards, deploy framework adapters |

---

## Step-by-step: hooks

Hooks are **event guards and interventions**; they are not a substitute for **Δ** unless you explicitly model a deny gate.

1. Start from **your** `hooks.json` and each referenced script. Narrative: [HOOK_CONVERT_EXAMPLE.md](HOOK_CONVERT_EXAMPLE.md).
2. **Formalize:** `/formalize-hook path/to/hooks.json` (and script paths if needed). Output documents events **E**, guard **g**, and intervention **I**.
3. **Review** `*-formalized.md` — confirm hooks do not choose the worker’s next control state except where documented as `continue: false` / deny.
4. **Synthesize:** `/synthesize-hook path/to/stem-formalized.md --framework langchain|strands`. Expect `on_event(...)` ingress and a manifest describing egress for the parent worker.
5. **Wire** at runtime boundaries (for example after tool observations), separate from the main **Δ** table ([KONVEXTRA_AGENTS.md §6](../KONVEXTRA_AGENTS.md)).

### Pipeline hooks (meta — not your app’s hooks)

When **you** type `/formalize-hook` or `/synthesize-tool` in Cursor chat, the **Konvextra project hook** may inject skill paths and checklists. That is documentation for the **formalize/synthesize workflow**, not a formalization of your product’s hook script. See [HOOKS.md](HOOKS.md).

---

## Step-by-step: full agent directory

When you have a **tree of agent code** (driver, tools, optional skills/hooks):

1. **Prepare** a root folder — example: [examples/naive-research-agent/](examples/naive-research-agent/).
2. **Formalize agent:**  
   `/formalize-agent --root path/to/dir [--files extra paths] [--framework langchain] [--skip-bootstrap]`  
   - Without `--skip-bootstrap`, missing component formalizations trigger delegated `/formalize-*` and `/synthesize-*` steps (same `--framework` for synthesis).  
   - Output: `<stem>-agent-formalized.md` with inventory, **component registry**, and **W** and/or **G** specs.
3. **Review** classification (worker, orchestrator, or hybrid) and transition/DAG tables.
4. **Synthesize agent:** `/synthesize-agent path/to/stem-agent-formalized.md --framework langchain|strands` → `*-agent-synthesized.py` and `*-agent-synthesis.md`.

**Walkthroughs:** [AGENT_CONVERT_EXAMPLE.md](AGENT_CONVERT_EXAMPLE.md), [examples/naive-research-agent/FORMALIZE_WALKTHROUGH.md](examples/naive-research-agent/FORMALIZE_WALKTHROUGH.md).

---

## Command cheat sheet

There are **ten** commands. Always use hyphens; always pick a component (or `agent`).

| Formalize | Synthesize |
|-----------|------------|
| `/formalize-hook` | `/synthesize-hook` + `--framework` |
| `/formalize-skill` | `/synthesize-skill` + `--framework` |
| `/formalize-tool` | `/synthesize-tool` + `--framework` |
| `/formalize-mcp-server` | `/synthesize-mcp-server` + `--framework` |
| `/formalize-agent` | `/synthesize-agent` + `--framework` |

Invocation shapes, outputs, and flags: [COMMANDS.md](COMMANDS.md).

---

## Worked examples

| Goal | Where to start |
|------|----------------|
| Skill as sub-EFSM **K** | [SKILL_CONVERT_EXAMPLE.md](SKILL_CONVERT_EXAMPLE.md), [examples/sample-skill-formalized.md](examples/sample-skill-formalized.md) |
| Claude Code skill (example input) | [CLAUDE_SKILL_EXAMPLE.md](CLAUDE_SKILL_EXAMPLE.md), [examples/claude-verified-change-skill-formalized.md](examples/claude-verified-change-skill-formalized.md) |
| Goal-directed W_G loops | [GOAL_LOOP_CONVERT_EXAMPLE.md](GOAL_LOOP_CONVERT_EXAMPLE.md), [reference/goal-directed-efsm.md](reference/goal-directed-efsm.md) |
| ML / RL theory (CartPole) | [../konvextra_ml_analysis/examples/cartpole/CARTPOLE_W_G.md](../konvextra_ml_analysis/examples/cartpole/CARTPOLE_W_G.md) |
| Hooks | [HOOK_CONVERT_EXAMPLE.md](HOOK_CONVERT_EXAMPLE.md), [examples/sample-hook-formalized.md](examples/sample-hook-formalized.md) |
| Tools | [TOOL_CONVERT_EXAMPLE.md](TOOL_CONVERT_EXAMPLE.md), [examples/sample-tool-formalized.md](examples/sample-tool-formalized.md) |
| MCP | [MCP_CONVERT_EXAMPLE.md](MCP_CONVERT_EXAMPLE.md), [examples/sample-mcp-formalized.md](examples/sample-mcp-formalized.md) |
| Synthesis from formalized | [SYNTHESIS_CONVERT_EXAMPLE.md](../synthesize_sdk_agents/SYNTHESIS_CONVERT_EXAMPLE.md) |
| LangChain research worker + formalize-agent | [examples/naive-research-agent/README.md](examples/naive-research-agent/README.md) |
| Hybrid agent tree (miniature) | [examples/sample-agent-tree/](examples/sample-agent-tree/), [AGENT_CONVERT_EXAMPLE.md](AGENT_CONVERT_EXAMPLE.md) |

---

## Project skill locations

Each slash command is implemented as a Cursor skill:

| Formalize | Synthesize |
|-----------|------------|
| [formalize-hook](../.cursor/skills/formalize-hook/SKILL.md) | [synthesize-hook](../.cursor/skills/synthesize-hook/SKILL.md) |
| [formalize-skill](../.cursor/skills/formalize-skill/SKILL.md) | [synthesize-skill](../.cursor/skills/synthesize-skill/SKILL.md) |
| [formalize-tool](../.cursor/skills/formalize-tool/SKILL.md) | [synthesize-tool](../.cursor/skills/synthesize-tool/SKILL.md) |
| [formalize-mcp-server](../.cursor/skills/formalize-mcp-server/SKILL.md) | [synthesize-mcp-server](../.cursor/skills/synthesize-mcp-server/SKILL.md) |
| [formalize-agent](../.cursor/skills/formalize-agent/SKILL.md) | [synthesize-agent](../.cursor/skills/synthesize-agent/SKILL.md) |

---

## Reference map

### Commands, composition, and meta-hooks

- [COMMANDS.md](COMMANDS.md) — all ten invocations and pipeline diagram  
- [COMPONENTS.md](COMPONENTS.md) — four component types, layers, agent tier §3c  
- [HOOKS.md](HOOKS.md) — Konvextra slash-command injection in Cursor  

### Convert narratives (end-to-end stories)

- [SKILL_CONVERT_EXAMPLE.md](SKILL_CONVERT_EXAMPLE.md)  
- [CLAUDE_SKILL_EXAMPLE.md](CLAUDE_SKILL_EXAMPLE.md)  
- [HOOK_CONVERT_EXAMPLE.md](HOOK_CONVERT_EXAMPLE.md)  
- [TOOL_CONVERT_EXAMPLE.md](TOOL_CONVERT_EXAMPLE.md)  
- [MCP_CONVERT_EXAMPLE.md](MCP_CONVERT_EXAMPLE.md)  
- [AGENT_CONVERT_EXAMPLE.md](AGENT_CONVERT_EXAMPLE.md)  
- [GOAL_LOOP_CONVERT_EXAMPLE.md](GOAL_LOOP_CONVERT_EXAMPLE.md)  

### Formal models and output templates

- [reference/efsm-model.md](reference/efsm-model.md), [reference/goal-directed-efsm.md](reference/goal-directed-efsm.md), [reference/skill-component-map.md](reference/skill-component-map.md), [reference/output-template.md](reference/output-template.md)  
- [reference/hook-model.md](reference/hook-model.md), [reference/hook-component-map.md](reference/hook-component-map.md), [reference/output-template-hook.md](reference/output-template-hook.md)  
- [reference/tool-model.md](reference/tool-model.md), [reference/tool-component-map.md](reference/tool-component-map.md), [reference/output-template-tool.md](reference/output-template-tool.md)  
- [reference/mcp-model.md](reference/mcp-model.md), [reference/mcp-component-map.md](reference/mcp-component-map.md), [reference/output-template-mcp.md](reference/output-template-mcp.md)  
- [reference/worker-orchestrator-model.md](reference/worker-orchestrator-model.md), [reference/agent-component-map.md](reference/agent-component-map.md), [reference/output-template-agent.md](reference/output-template-agent.md)  

### Synthesis

- [synthesize_sdk_agents/README.md](../synthesize_sdk_agents/README.md)  
- [synthesize_sdk_agents/reference/agent-boundaries.md](../synthesize_sdk_agents/reference/agent-boundaries.md)  
- [synthesize_sdk_agents/reference/framework-patterns.md](../synthesize_sdk_agents/reference/framework-patterns.md)  
- [synthesize_sdk_agents/reference/output-template-agent-synthesis.md](../synthesize_sdk_agents/reference/output-template-agent-synthesis.md)  

### In-repo sample inputs

- [examples/](examples/) — `sample-skill`, hook, tool, MCP, `sample-agent-tree`, `naive-research-agent`  