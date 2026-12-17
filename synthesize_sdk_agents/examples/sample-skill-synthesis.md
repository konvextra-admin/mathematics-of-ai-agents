# Synthesis manifest: validate-and-summarize-doc

## Provenance

| Field | Value |
|-------|--------|
| Formalized source | `formalize_sdk_agents/examples/sample-skill-formalized.md` |
| Framework | langchain |
| Synthesized module | `synthesize_sdk_agents/examples/sample-skill-synthesized.py` |
| Date | 2025-12-17 |

## Ingress

| Entrypoint | When caller invokes | Arguments |
|------------|---------------------|-----------|
| `run_skill` | Parent worker finished BUILD / has document path | `initial_path`, optional `ask_user_for_path`, `run_extract`, `propose_summary` |

## Egress

| Return | Meaning for parent worker W |
|--------|------------------------------|
| `status == "SUCCESS"` | Sub-skill K completed; use `c["summary"]` |
| `status == "FAILURE"` | K terminal fail; parent should not claim success |
| `c` | Extended context dict for parent merge |

## Dependencies

- `langchain-openai==1.8.10`, `pydantic` (SummaryProposal schema)
- `OPENAI_API_KEY`, `OPENAI_MODEL` for SUMMARIZE state only

## Wiring example

```python
from sample_skill_synthesized import run_skill

status, c = run_skill(document_path, ask_user_for_path=prompt_user_path)
if status == "SUCCESS":
    worker_state = "PUBLISH"
    worker_c["summary"] = c["summary"]
else:
    worker_state = "WORKER_FAILURE"
```

## Ingress/egress map

| Manifest row | Function in `-synthesized.py` |
|--------------|-------------------------------|
| run_skill ingress | `run_skill` |
| Terminal egress | return `status, c` |
| Δ transitions | `delta` |
| DECIDE SUMMARIZE | `propose_summary_lc` |

## Non-goals

- Not a Konvextra runtime or orchestrator DAG scheduler
- Parent worker Δ not included in this module