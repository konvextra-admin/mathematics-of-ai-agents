# Agent conversion example: directory → components → agent formalized → synthesized driver

End-to-end narrative for [formalize-agent](../.cursor/skills/formalize-agent/SKILL.md) and [synthesize-agent](../.cursor/skills/synthesize-agent/SKILL.md). Component commands: [COMMANDS.md](COMMANDS.md).

## Sample tree

Input layout: [examples/sample-agent-tree/](examples/sample-agent-tree/)

| Path | Role |
|------|------|
| `driver.py` | Macro scheduler + per-vertex worker |
| `tasks.json` | DAG edges (`research` → `summarize`) |
| `tools/path_check.py` | Tool **T** |
| `skills/mini-skill/SKILL.md` | Local skill (optional; exemplar binds **K1** to repo `sample-skill`) |
| `hooks/hooks.json` | Hook config |

## Pipeline

```text
sample-agent-tree/
  -- bootstrap (when artifacts missing) -->
       /formalize-{skill,tool,hook,mcp-server} …
       /synthesize-{…} --framework langchain
  -- /formalize-agent --root sample-agent-tree --framework langchain -->
       sample-agent-agent-formalized.md
  -- /synthesize-agent sample-agent-agent-formalized.md --framework langchain -->
       sample-agent-agent-synthesized.py
       + sample-agent-agent-synthesis.md
```

## Formalize agent

```text
/formalize-agent --root formalize_sdk_agents/examples/sample-agent-tree --framework langchain
```

Phases (see skill workflow):

1. **Inventory** — classify driver, `tasks.json`, tools, skills, hooks.
2. **Bootstrap** — run eight component commands for missing `*-formalized.md` / `*-synthesized.py` (delegation in chat; same `--framework`).
3. **Classify** — hybrid (macro **G** + **W** per vertex); optional `--kind worker|orchestrator|hybrid`.
4. **Formalize** — registry table, **G** vertices/edges, **W_research** transition table with Δ row ids.
5. **HiTL** — LangChain vs Strands for agent reference snippet only.
6. **Output** — [sample-agent-agent-formalized.md](examples/sample-agent-agent-formalized.md).

Exemplar theory: [worker-orchestrator-model.md](reference/worker-orchestrator-model.md), [agent-component-map.md](reference/agent-component-map.md).

## Synthesize agent

```text
/synthesize-agent formalize_sdk_agents/examples/sample-agent-agent-formalized.md --framework langchain
```

Produces:

- [sample-agent-agent-synthesized.py](../synthesize_sdk_agents/examples/sample-agent-agent-synthesized.py) — `run_orchestrator` with `# VERTEX` / `# STATE` comments tied to formal Δ rows.
- [sample-agent-agent-synthesis.md](../synthesize_sdk_agents/examples/sample-agent-agent-synthesis.md) — registry imports and wiring diagram.

Ingress/egress: [agent-boundaries.md](../synthesize_sdk_agents/reference/agent-boundaries.md) **Agent driver** section.

## Hybrid miniature (2 vertices)

Macro **G:**

```mermaid
flowchart LR
  research --> summarize
```

**W_research** inside vertex `research` uses registry **T1** (`tool_core`) and optional **K1** (`run_skill`). **W_summarize** checks `c.research_done`. Retry cycles are not DAG back-edges ([SKILL_CONVERT_EXAMPLE.md §6](SKILL_CONVERT_EXAMPLE.md)).

## Skip bootstrap

When component artifacts already exist:

```text
/formalize-agent --root formalize_sdk_agents/examples/sample-agent-tree --skip-bootstrap
```

Missing synthesized modules surface under **Gaps** instead of auto-running component skills.

## Naive research agent (LangChain worker + feedback loop)

Runnable tree: [examples/naive-research-agent/](examples/naive-research-agent/)

- **Worker** `research_driver.py` — DECIDE states use LangChain; read/write tools; critique → revise loop
- **Goldens:** [naive-research-agent-agent-formalized.md](examples/naive-research-agent/naive-research-agent-agent-formalized.md), tool `*-formalized.md`
- **Walkthrough:** [FORMALIZE_WALKTHROUGH.md](examples/naive-research-agent/FORMALIZE_WALKTHROUGH.md)

```text
/formalize-agent --root formalize_sdk_agents/examples/naive-research-agent --skip-bootstrap --framework langchain
```

## Further reading

| Doc | Use |
|-----|-----|
| [COMPONENTS.md](COMPONENTS.md) | Agent tier + composition |
| [SKILL_CONVERT_EXAMPLE.md §7](SKILL_CONVERT_EXAMPLE.md) | Worker vs orchestrator signals |
| [output-template-agent.md](reference/output-template-agent.md) | Formalized layout |
| [output-template-agent-synthesis.md](../synthesize_sdk_agents/reference/output-template-agent-synthesis.md) | Synthesis manifest |