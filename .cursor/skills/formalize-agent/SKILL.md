---
name: formalize-agent
description: >-
  Formalize an agent codebase (directory and/or file list) into Konvextra worker W and/or
  orchestrator G markdown with component registry, optional bootstrap via formalize-*
  and synthesize-*, and an annotated driver reference snippet. Use with /formalize-agent,
  --root, --files, --kind, and when the user asks to formalize an agent assembly or DAG.
disable-model-invocation: true
---

# formalize-agent

Transforms agent source (tree and/or explicit paths) into **`<stem>-agent-formalized.md`**, wiring formal **W** and/or **G** to synthesized component modules when available.

Theory: [KONVEXTRA_AGENTS.md](../../../KONVEXTRA_AGENTS.md) §2, §4. References: [reference.md](reference.md), [formalize_sdk_agents/](../../../formalize_sdk_agents/).

## Invocation

```text
/formalize-agent --root <dir> [--files path1,path2,...] [--kind worker|orchestrator|hybrid]
  [--framework langchain|strands|lc] [--out <stem>] [--skip-bootstrap]
```

| Flag | Required | Meaning |
|------|----------|---------|
| `--root` | One of `--root` or `--files` | Walk tree for components and driver (see [agent-component-map.md](../../../formalize_sdk_agents/reference/agent-component-map.md)) |
| `--files` | One of `--root` or `--files` | Comma-separated extra paths or sole input list |
| `--kind` | No | Override auto classification |
| `--framework` | **Yes when bootstrap runs** `/synthesize-*` | Shared framework for all component syntheses in this run |
| `--out` | No | Output stem (default: directory basename under `--root`, or first file stem) |
| `--skip-bootstrap` | No | Do not run component formalize/synthesize; gap-list missing artifacts |

Default output path: beside `--root` as `<stem>-agent-formalized.md`, or beside first `--files` entry.

Do not commit unless the user asks.

## Workflow progress

```text
- [ ] A. Ingest: source inventory
- [ ] B. Discover components and artifact status
- [ ] C. Bootstrap missing formalized/synthesized (unless --skip-bootstrap)
- [ ] D. Classify agent kind (auto + --kind override)
- [ ] E. Build W and/or G formal model + composition mapping
- [ ] F. HiTL — framework for agent reference snippet only
- [ ] G. Write <stem>-agent-formalized.md
```

---

## Phase A — Ingest

1. Collect every file under `--root` (respect `.gitignore` when present; skip `node_modules`, `.venv`, `__pycache__`).
2. Add every `--files` path explicitly.
3. Build **Source inventory** table: path, role guess, size, short note.
4. Identify **driver** candidates (main entry, `run_*`, agent constructors) and **orchestrator config** (JSON/graph).

---

## Phase B — Discover components

Using [agent-component-map.md](../../../formalize_sdk_agents/reference/agent-component-map.md):

1. List skill, hook, tool, mcp-server candidates with **formalize input** path.
2. For each, check sibling or expected `*-formalized.md`, `*-synthesized.py`, `*-synthesis.md`.
3. Draft **component registry** rows (ids K1, T1, H1, M1, …).

If `--skip-bootstrap` and required registry rows lack synthesized modules, record under **Gaps** and stop before Phase E unless user waived components.

---

## Phase C — Bootstrap (conditional)

Skip entirely when `--skip-bootstrap`.

When formalized or synthesized artifacts are missing:

1. Confirm `--framework` is set; if not, AskQuestion once for langchain vs strands.
2. For each missing component, **delegate in chat** (no subprocess engine):
   - `/formalize-{hook|skill|tool|mcp-server} <primary-input>`
   - Follow that skill’s HiTL for **component** reference code when needed.
   - `/synthesize-{component} <stem>-formalized.md --framework <same>`
3. Re-scan inventory; update registry paths.
4. Do not proceed to Phase E until registry is consistent or gaps are explicit stubs.

---

## Phase D — Classify agent kind

Apply [SKILL_CONVERT_EXAMPLE.md §7](../../../formalize_sdk_agents/SKILL_CONVERT_EXAMPLE.md) decision table:

| Signals | Kind |
|---------|------|
| Single driver loop, phased tool/skill calls | **worker** |
| `depends_on`, task DAG JSON, topo/parallel ranks | **orchestrator** |
| Both | **hybrid** |

Record signals and confidence. **`--kind` overrides** auto result. Document in **Classification** section.

---

## Phase E — Formal model

### Worker (kind worker, or each hybrid vertex)

Build **W = (S, C, Σ, Δ, s₀, F)** per [worker-orchestrator-model.md](../../../formalize_sdk_agents/reference/worker-orchestrator-model.md):

- State inventory, transition table with **Δ row** ids, context model, mermaid LR diagram.
- Bind states to **registry** ingress (`run_skill`, `tool_core`, `on_event`, MCP gateway).
- DECIDE states only where the source uses LLM proposals; guards use trusted observations.

### Orchestrator (kind orchestrator or hybrid macro/micro)

Build **G = (V, E)**:

- Vertex table with completion predicates and skip-on-failure policy.
- Edge list, topological order, scheduling mermaid.
- Each vertex links to registry module or nested **W** subsection.

### Composition mapping

Table from inventory paths → W state / G vertex → registry id.

### Goal-directed profile (W_G)

When the driver has **evaluate → accept/reject → replan** (e.g. critique, revise, benchmark gate, test pass loop):

1. Set worker profile **goal_directed** in classification notes.
2. Add **## Goal-directed specification (W_G)** per [output-template-agent.md](../../../formalize_sdk_agents/reference/output-template-agent.md) and [goal-directed-efsm.md](../../../formalize_sdk_agents/reference/goal-directed-efsm.md).
3. Document **G**, **E(x,g)**, **A(y,g)**, and **B** separately—never conflate model completion with **A**.
4. Map macro PLAN / IMPLEMENT / EVALUATE to micro states; include EVALUATE piecewise **Δ** (SUCCESS | PLAN | FAILURE).
5. Note non-convergence risk; optional **x***, stagnation, **B_max** under Verification.

Example mapping: [GOAL_LOOP_CONVERT_EXAMPLE.md](../../../formalize_sdk_agents/GOAL_LOOP_CONVERT_EXAMPLE.md).

---

## Phase F — Reference snippet (HiTL)

**Stop.** AskQuestion for LangChain vs Strands before writing **agent driver sketch** in the output (same options as [formalize-skill](../formalize-skill/SKILL.md) Phase D).

The snippet:

- Imports registry `*-synthesized.py` modules only.
- Shows `delta` loop or `run_orchestrator` scheduler skeleton.
- **No nested functions**; **no type hints** on driver functions; CoT step comments.
- Does not duplicate component implementations.

If user pre-declared framework in the same turn, still confirm unless they said to skip HiTL.

---

## Phase G — Write output

Follow [output-template-agent.md](../../../formalize_sdk_agents/reference/output-template-agent.md).

Filename: **`<stem>-agent-formalized.md`**.

Next step line:

```text
/synthesize-agent <stem>-agent-formalized.md --framework langchain|strands
```

Quality check:

- Registry ingress symbols match [agent-boundaries.md](../../../synthesize_sdk_agents/reference/agent-boundaries.md).
- Mermaid diagrams match tables.
- No retry cycles as DAG back-edges.
- Orchestrator sections omit tool/skill as edges.

## Example

[sample-agent-tree/](../../../formalize_sdk_agents/examples/sample-agent-tree/) → [sample-agent-agent-formalized.md](../../../formalize_sdk_agents/examples/sample-agent-agent-formalized.md).

Walkthrough: [AGENT_CONVERT_EXAMPLE.md](../../../formalize_sdk_agents/AGENT_CONVERT_EXAMPLE.md). Commands: [COMMANDS.md](../../../formalize_sdk_agents/COMMANDS.md).