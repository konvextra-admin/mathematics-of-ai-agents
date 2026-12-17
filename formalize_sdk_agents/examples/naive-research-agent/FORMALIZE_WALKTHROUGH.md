# What `/formalize-agent` does to the naive research agent

This walkthrough follows [formalize-agent](../../../../.cursor/skills/formalize-agent/SKILL.md) phases on [naive-research-agent/](.) — a LangChain research **worker** with read/write tools and a critique feedback loop.

## 1. What the agent does

The driver loads `data/question.md`, reads note files via **T_read**, drafts markdown with the LLM at **DRAFT**, writes `output/report.md` via **T_write**, then **CRITIQUE** may loop through **REVISE** and rewrite until satisfied or `max_revisions` is reached.

```mermaid
flowchart LR
  INIT --> PLAN_READ
  PLAN_READ --> READ_NOTES
  READ_NOTES --> DRAFT
  DRAFT --> WRITE_REPORT
  WRITE_REPORT --> CRITIQUE
  CRITIQUE -->|satisfied| SUCCESS
  CRITIQUE -->|revise| REVISE
  REVISE --> WRITE_REPORT
```

Contrast with a bare LangChain `create_agent` loop: see [PROBLEM_WITH_AGENTS.md](../../../../PROBLEM_WITH_AGENTS.md) Example 3 and [README.md](README.md).

## 2. Phase A — Inventory

| Path | Role guess | Formalize input |
|------|------------|-----------------|
| `research_driver.py` | driver | maps to **W** |
| `tools/read_workspace.py` | tool | `/formalize-tool tools/read_workspace.py` |
| `tools/write_report.py` | tool | `/formalize-tool tools/write_report.py` |
| `data/question.md` | config | in **C** at INIT |
| `data/notes/*.md` | external evidence | read via T_read |
| `requirements.txt` | config | dependency note only |

See [agent-component-map.md](../../reference/agent-component-map.md) heuristics.

## 3. Phase B–C — Discovery and bootstrap

For each tool, formalize-agent checks for `*-formalized.md` and (unless `--skip-bootstrap`) `*-synthesized.py`.

| Component | Formalized golden | Bootstrap commands |
|-----------|-------------------|---------------------|
| T_read | [tools/read_workspace-formalized.md](tools/read_workspace-formalized.md) | `/formalize-tool tools/read_workspace.py` then `/synthesize-tool tools/read_workspace-formalized.md --framework langchain` |
| T_write | [tools/write_report-formalized.md](tools/write_report-formalized.md) | same pattern |

When formalized files already exist (this repo), use:

```text
/formalize-agent --root formalize_sdk_agents/examples/naive-research-agent --skip-bootstrap --framework langchain
```

Component **HiTL** (LangChain vs Strands) applies only if you regenerate reference code inside each tool `*-formalized.md`; agent HiTL applies to the **driver sketch** in the agent formalized file.

## 4. Phase D — Classification

| Signal | Result |
|--------|--------|
| Single `research_driver.py` state machine | **worker** |
| No `depends_on` / task DAG JSON | not orchestrator |
| Critique loop inside `delta` | cyclic **W**, not a DAG back-edge |

**Chosen kind:** `worker` (optional `--kind worker` override).

## 4b. Goal-directed (W_G) view

The critique loop is an **EVALUATE** branch of [W_G](../../reference/goal-directed-efsm.md): **A** = `critique_satisfied`, **B** = `revision_attempts` vs `max_revisions`. Micro-states CRITIQUE and REVISE map to macro EVALUATE and PLAN. Details: [naive-research-agent-agent-formalized.md](../naive-research-agent-agent-formalized.md#goal-directed-specification-w_g) and [GOAL_LOOP_CONVERT_EXAMPLE.md](../../GOAL_LOOP_CONVERT_EXAMPLE.md).

## 5. Phase E — Formal model extraction

| Source | Formal artifact |
|--------|-----------------|
| `while state not in TERMINALS` | **W** run loop |
| `propose_reads_*`, `propose_draft_*`, … | DECIDE states |
| `read_workspace_core(...)` | READ_NOTES + **T_read** (Δ rows 3–4) |
| `write_report_core(...)` | WRITE_REPORT + **T_write** (Δ rows 6–7) |
| `critique_satisfied` / `revision_attempts` | CRITIQUE guards (Δ rows 8–11) |

Full tables: [naive-research-agent-agent-formalized.md](naive-research-agent-agent-formalized.md).

## 6. Compare to checked-in golden

Running `/formalize-agent` on this tree should reproduce:

- **Component registry** with T_read, T_write
- **11-row** transition table including critique loop
- **Worker** kind (no orchestrator section required)
- **Gaps** for path authorization and stub LLM mode

Differences expected: provenance date, minor wording.

## 7. Next commands

| Goal | Command |
|------|---------|
| Re-formalize agent only | `/formalize-agent --root …/naive-research-agent --skip-bootstrap` |
| Synthesize tools | `/synthesize-tool tools/read_workspace-formalized.md --framework langchain` |
| Synthesize wired driver | `/synthesize-agent naive-research-agent-agent-formalized.md --framework langchain` (after registry modules exist) |

References: [COMMANDS.md](../../COMMANDS.md), [worker-orchestrator-model.md](../../reference/worker-orchestrator-model.md), [AGENT_CONVERT_EXAMPLE.md](../../AGENT_CONVERT_EXAMPLE.md).