# Naive research agent (Konvextra-shaped LangChain)

A minimal **worker** that answers a research question from local notes, writes `output/report.md`, and runs a **critique → revise** feedback loop with bounded `revision_attempts`.

## Run

```bash
cd formalize_sdk_agents/examples/naive-research-agent
python -m pip install -r requirements.txt
python research_driver.py
```

Without `OPENAI_API_KEY`, the driver uses **stub** LLM proposals (deterministic) so the loop still completes. With API access:

```bash
set OPENAI_API_KEY=...
set OPENAI_MODEL=gpt-4o-mini
python research_driver.py
```

## Architecture

| Piece | Konvextra role |
|-------|----------------|
| `research_driver.py` | Worker **W** — `delta` + DECIDE states |
| `tools/read_workspace.py` | Tool **T_read** — returns `{ok, snippets}` |
| `tools/write_report.py` | Tool **T_write** — returns `{ok, bytes_written}` |

LangChain is used only inside `propose_*` helpers at DECIDE states (`PLAN_READ`, `DRAFT`, `CRITIQUE`, `REVISE`). Tools do not set worker control state.

## Contrast: “naive” LangChain loop

This repo intentionally avoids stopping at:

```python
from langchain.agents import create_agent

agent = create_agent(model=model, tools=[read_file, write_file])
```

See [PROBLEM_WITH_AGENTS.md](../../../PROBLEM_WITH_AGENTS.md) Example 3 — `Terminated(τ) ⇏ GoalSatisfied(τ)` without an explicit verification state. This example adds **CRITIQUE** and **REVISE** in **Δ**, not as free-form chat.

## Formalize

What `/formalize-agent` does to this tree: [FORMALIZE_WALKTHROUGH.md](FORMALIZE_WALKTHROUGH.md).

```text
/formalize-agent --root formalize_sdk_agents/examples/naive-research-agent --framework langchain
```

Reference formalized outputs (goldens): `tools/*-formalized.md`, `naive-research-agent-agent-formalized.md`.