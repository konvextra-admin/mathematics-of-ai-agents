# Formalized agent: naive-research-agent

## Provenance

| Field | Value |
|-------|--------|
| Root | `formalize_sdk_agents/examples/naive-research-agent` |
| Additional files | — |
| Output | `formalize_sdk_agents/examples/naive-research-agent/naive-research-agent-agent-formalized.md` |
| Date | 2025-12-17 |
| Agent kind | worker (auto-detect high; override none) |
| Implementation framework | LangChain (exemplar) |
| Model reference | [KONVEXTRA_AGENTS.md](../../../KONVEXTRA_AGENTS.md) · [worker-orchestrator-model.md](../../reference/worker-orchestrator-model.md) |

## Informal summary

Single worker answers a research question from `data/notes/`, drafts markdown, writes `output/report.md`, and loops **CRITIQUE → REVISE → WRITE_REPORT** until satisfied or `max_revisions` exceeded. LangChain structured output only at DECIDE states; file IO via **T_read** and **T_write**.

## Source inventory

| Path | Role guess | Size | Notes |
|------|------------|------|-------|
| research_driver.py | driver | medium | W loop, run_agent ingress |
| tools/read_workspace.py | tool | small | T_read |
| tools/write_report.py | tool | small | T_write |
| data/question.md | config | small | Research prompt |
| data/notes/*.md | config | small | Evidence files |
| output/report.md | output | runtime | Written by agent |
| requirements.txt | config | tiny | langchain-openai |

## Classification

| Signal | Points to |
|--------|-----------|
| One `research_driver.py` with while-loop over states | worker |
| No tasks.json / depends_on graph | not orchestrator |
| CRITIQUE↔REVISE cycle inside driver | intra-agent EFSM |

**Chosen kind:** worker

## Component registry

| Id | Kind | Source input | Formalized | Synthesized .py | Synthesis manifest | Ingress |
|----|------|--------------|------------|-----------------|-------------------|---------|
| T_read | tool | tools/read_workspace.py | tools/read_workspace-formalized.md | (run `/synthesize-tool` …) | — | tool_core |
| T_write | tool | tools/write_report.py | tools/write_report-formalized.md | (run `/synthesize-tool` …) | — | tool_core |

## Worker specification

### Tuple

```text
W = (S, C, Σ, Δ, s₀, F)
```

- **S:** INIT, PLAN_READ, READ_NOTES, DRAFT, WRITE_REPORT, CRITIQUE, REVISE, SUCCESS, FAILURE
- **C:** workspace_root, question_path, report_path, question, read_paths, snippet_block, report_body, revision_attempts, max_revisions, critique_satisfied, critique_feedback, read_outcome, write_outcome
- **Σ:** START, PATHS_PROPOSED, TOOL_OK, TOOL_FAIL, DRAFT_DONE, WRITE_OK, WRITE_FAIL, SATISFIED, NEEDS_REVISION, REVISION_DONE
- **s₀:** INIT
- **F:** SUCCESS, FAILURE

### State inventory

| State | Intent | Context read | Context write | Admissible events | Registry refs |
|-------|--------|--------------|---------------|-------------------|---------------|
| INIT | Load question file | question_path | question | START | — |
| PLAN_READ | DECIDE paths | question | read_paths | PATHS_PROPOSED | — |
| READ_NOTES | Invoke T_read | read_paths | snippet_block, read_outcome | TOOL_OK, TOOL_FAIL | T_read |
| DRAFT | DECIDE report | snippet_block, question | report_body | DRAFT_DONE | — |
| WRITE_REPORT | Invoke T_write | report_body, report_path | write_outcome | WRITE_OK, WRITE_FAIL | T_write |
| CRITIQUE | DECIDE quality | report_body, question | critique_* | SATISFIED, NEEDS_REVISION | — |
| REVISE | DECIDE edit | feedback, report_body | report_body, revision_attempts | REVISION_DONE | — |
| SUCCESS | Terminal | critique_satisfied | — | — | — |
| FAILURE | Terminal | — | — | — | — |

### Transition table

| From | Event / guard | Context update | To | Δ row |
|------|---------------|----------------|-----|-------|
| INIT | START | question := file | PLAN_READ | 1 |
| PLAN_READ | PATHS_PROPOSED | read_paths := propose | READ_NOTES | 2 |
| READ_NOTES | TOOL_OK | snippet_block | DRAFT | 3 |
| READ_NOTES | TOOL_FAIL | — | FAILURE | 4 |
| DRAFT | DRAFT_DONE | report_body := propose | WRITE_REPORT | 5 |
| WRITE_REPORT | WRITE_OK | write_outcome | CRITIQUE | 6 |
| WRITE_REPORT | WRITE_FAIL | — | FAILURE | 7 |
| CRITIQUE | SATISFIED | critique_satisfied:=true | SUCCESS | 8 |
| CRITIQUE | NEEDS_REVISION ∧ attempts < max | — | REVISE | 9 |
| CRITIQUE | NEEDS_REVISION ∧ attempts ≥ max | — | FAILURE | 10 |
| REVISE | REVISION_DONE | attempts++, body updated | WRITE_REPORT | 11 |

### Context model

| Field | Worker | External | In P(s,c) |
|-------|--------|----------|-----------|
| question | yes | data/question.md | yes at DECIDE |
| snippet_block | yes | notes files via T_read | yes at DRAFT |
| report_body | yes | output via T_write | yes at CRITIQUE, REVISE |

### State diagram

```mermaid
flowchart LR
  INIT --> PLAN_READ
  PLAN_READ --> READ_NOTES
  READ_NOTES -->|ok| DRAFT
  READ_NOTES -->|fail| FAILURE
  DRAFT --> WRITE_REPORT
  WRITE_REPORT -->|ok| CRITIQUE
  WRITE_REPORT -->|fail| FAILURE
  CRITIQUE -->|satisfied| SUCCESS
  CRITIQUE -->|revise| REVISE
  CRITIQUE -->|max attempts| FAILURE
  REVISE --> WRITE_REPORT
```

## Goal-directed specification (W_G)

Worker profile: **goal_directed**. Reference: [goal-directed-efsm.md](../../reference/goal-directed-efsm.md), [GOAL_LOOP_CONVERT_EXAMPLE.md](../../GOAL_LOOP_CONVERT_EXAMPLE.md).

### Goal G

Answer the research `question` using note files; output acceptable markdown in `report_path`.

### Evaluation E and acceptance A

| Component | Definition |
|-----------|------------|
| E | `propose_critique` → `critique_feedback`, `critique_satisfied` proposal fields |
| A | `critique_satisfied == true` (trusted after DECIDE; not user chat termination) |

### Budget B

| Field | Limit |
|-------|-------|
| `revision_attempts` | `< max_revisions` (default 2) for another CRITIQUE→REVISE cycle |

### W_G context schema

| Field | Maps to **c** |
|-------|----------------|
| g | `question` |
| p_t | `read_paths`, draft/revision plans (implicit in DECIDE states) |
| x_t | `report_body` |
| y_t | `critique_feedback`, `critique_satisfied` |
| h_t | prior write outcomes, optional extension |
| b_t | `max_revisions - revision_attempts` |

### Macro-state mapping

| Macro | Micro states |
|-------|--------------|
| PLAN | INIT, PLAN_READ, DRAFT, REVISE |
| IMPLEMENT | READ_NOTES, WRITE_REPORT |
| EVALUATE | CRITIQUE |

### W_G EVALUATE branch

| Guard | Next |
|-------|------|
| A satisfied | SUCCESS |
| ¬A ∧ budget | REVISE → WRITE_REPORT → CRITIQUE (PLAN micro) |
| ¬A ∧ ¬budget | FAILURE |

## Agent composition mapping

| Source artifact | Konvextra role | W state | Notes |
|-----------------|----------------|---------|-------|
| research_driver.py:delta | Δ | all rows | Trusted transitions |
| propose_reads_* | DECIDE | PLAN_READ | LangChain or stub |
| read_workspace.tool_core | T | READ_NOTES | T_read |
| propose_draft_* | DECIDE | DRAFT | LangChain or stub |
| write_report.tool_core | T | WRITE_REPORT | T_write |
| propose_critique_* | DECIDE | CRITIQUE | Feedback loop guard |
| propose_revision_* | DECIDE | REVISE | Loop back to write |

## Reference implementation (agent driver sketch)

```python
# STATE: INIT | Δ row 1
# Import T_read, T_write from tools.* — synthesis wires registry modules.

def run_agent(workspace_root, question_path, report_path, deps=None):
    state = "INIT"
    c = initial_context(...)
    while state not in ("SUCCESS", "FAILURE"):
        state, c = delta(state, c, deps)
    return state, c

def delta(state, c, deps):
    if state == "PLAN_READ":
        # DECIDE — LangChain structured output only
        c["read_paths"] = propose_reads_lc(c["question"])
        return "READ_NOTES", c
    if state == "READ_NOTES":
        # Δ row 3 — T_read
        o = read_workspace_core({"paths": c["read_paths"]}, env)
        ...
```

## Gaps and instruction-only regions

| Location | Issue | Recommendation |
|----------|-------|----------------|
| Path reads/writes | No allowlist | Add A_allowed paths under workspace/data and workspace/output |
| CI | Stub LLM when no API key | Document in README |
| create_agent contrast | Doc-only | See README; not part of W |

## Non-goals

- Not a LangGraph graph export
- Synthesized tool modules not checked in; run `/synthesize-tool` per registry row

## Next step

`/synthesize-agent naive-research-agent-agent-formalized.md --framework langchain` (after tool synthesis optional)