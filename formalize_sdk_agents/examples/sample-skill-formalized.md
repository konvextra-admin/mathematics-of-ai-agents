# Formalized skill: validate-and-summarize-doc

## Provenance

| Field | Value |
|-------|--------|
| Source | `formalize_sdk_agents/examples/sample-skill.md` |
| Formalized | `formalize_sdk_agents/examples/sample-skill-formalized.md` |
| Date | 2025-12-17 |
| Implementation framework | LangChain (exemplar) |
| Model reference | [KONVEXTRA_AGENTS.md](../../KONVEXTRA_AGENTS.md) |

## Informal summary

Sub-skill K ingests a document path, extracts text via a script, validates length, optionally retries once with a new path from the user, then produces a bounded summary. Success requires passing validation before summarization.

## EFSM specification

### Tuple

```text
K = (Sₖ, Cₖ, Σₖ, Δₖ, sₖ₀, Fₖ)
```

- **Sₖ:** READ, EXTRACT, VALIDATE, AWAIT_ALT_PATH, SUMMARIZE, SUCCESS, FAILURE
- **Cₖ:** path, text, validation_passed, alt_path_attempted, summary, checklist flags
- **Σₖ:** START, SCRIPT_OK, SCRIPT_FAIL, VALIDATION_PASS, VALIDATION_FAIL, USER_RESPONDED, SUMMARY_DONE
- **sₖ₀:** READ
- **Fₖ:** SUCCESS, FAILURE

### State inventory

| State | Intent | Context read | Context write | Admissible events |
|-------|--------|--------------|---------------|-------------------|
| READ | Resolve input path | path (from task) | path | START |
| EXTRACT | Run extract script | path | text | SCRIPT_OK, SCRIPT_FAIL |
| VALIDATE | Check text rules | text | validation_passed | VALIDATION_PASS, VALIDATION_FAIL |
| AWAIT_ALT_PATH | One user retry | alt_path_attempted | path, alt_path_attempted | USER_RESPONDED |
| SUMMARIZE | LLM summary | text | summary | SUMMARY_DONE |
| SUCCESS | Terminal ok | summary | — | — |
| FAILURE | Terminal fail | — | status_message | — |

### Transition table

| From | Event / guard | Context update | To |
|------|---------------|----------------|-----|
| READ | START | c.path from task | EXTRACT |
| EXTRACT | SCRIPT_OK | c.text := stdout | VALIDATE |
| EXTRACT | SCRIPT_FAIL | — | FAILURE |
| VALIDATE | VALIDATION_PASS | c.validation_passed := true | SUMMARIZE |
| VALIDATE | VALIDATION_FAIL ∧ ¬c.alt_path_attempted | c.alt_path_attempted := true | AWAIT_ALT_PATH |
| VALIDATE | VALIDATION_FAIL ∧ c.alt_path_attempted | — | FAILURE |
| AWAIT_ALT_PATH | USER_RESPONDED | c.path := user path | EXTRACT |
| SUMMARIZE | SUMMARY_DONE | c.summary := model output | SUCCESS |

### Context model (worker / external / LLM)

| Field | Worker | External | In LLM context P(s,c) |
|-------|--------|----------|-------------------------|
| path | yes | file at path | no (until excerpt needed) |
| text | yes | — | yes in SUMMARIZE |
| summary | yes | — | output only |

### State diagram

```mermaid
flowchart LR
  READ --> EXTRACT
  EXTRACT -->|SCRIPT_OK| VALIDATE
  EXTRACT -->|SCRIPT_FAIL| FAILURE
  VALIDATE -->|pass| SUMMARIZE
  VALIDATE -->|fail once| AWAIT_ALT_PATH
  VALIDATE -->|fail twice| FAILURE
  AWAIT_ALT_PATH --> EXTRACT
  SUMMARIZE --> SUCCESS
```

## Skill component mapping

| Source section (input skill) | EFSM role | Notes |
|------------------------------|-----------|--------|
| frontmatter `description` | c₀ task framing | Defines invocation scope |
| Steps 1–2 | READ, EXTRACT | Script event SCRIPT_* |
| Step 3 | VALIDATE guard | Deterministic, not LLM |
| Step 4 | AWAIT_ALT_PATH branch | Single retry guard |
| Step 5 | SUMMARIZE | DECIDE state |
| Workflow checklist | progress bits in Cₖ | Mirrors state completion |
| Scripts block | Σₖ SCRIPT_OK/FAIL | Trusted exit code |
| Output format | P in SUMMARIZE | Template for response |

## Gaps and instruction-only risks

- Summary step is prose-only in source; formalization requires SUMMARY_DONE only after structured output passes length guard.
- `extract_text.py` is referenced but not in repo; implementation uses placeholder `run_extract`.

## Reference implementation (LangChain)

### Architecture

Outer `run_skill` loop implements Δ. LangChain used only in SUMMARIZE via `propose_summary`.

### Module: `validate_summarize_lc.py`

```python
import os
import subprocess

from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field


class SummaryProposal(BaseModel):
    summary: str = Field(description="At most three sentences")


def run_extract(path):
    # EXTRACT: deterministic tool; observation drives Δ.
    result = subprocess.run(
        ["python", "scripts/extract_text.py", path],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return None
    return result.stdout


def valid_text(text):
    # VALIDATE guard from skill step 3.
    return text is not None and len(text.strip()) >= 50


def propose_summary(text):
    # SUMMARIZE / DECIDE: application still owns transition to SUCCESS.
    model = ChatOpenAI(model=os.environ["OPENAI_MODEL"], timeout=30, max_retries=0)
    planner = model.with_structured_output(SummaryProposal, method="json_schema", strict=True)
    return planner.invoke(f"Summarize in at most three sentences:\n\n{text}")


def run_skill(initial_path, ask_user_for_path):
    state = "READ"
    c = {
        "path": initial_path,
        "text": None,
        "validation_passed": False,
        "alt_path_attempted": False,
        "summary": None,
    }

    while state not in ("SUCCESS", "FAILURE"):
        if state == "READ":
            state = "EXTRACT"
        elif state == "EXTRACT":
            c["text"] = run_extract(c["path"])
            state = "FAILURE" if c["text"] is None else "VALIDATE"
        elif state == "VALIDATE":
            if valid_text(c["text"]):
                c["validation_passed"] = True
                state = "SUMMARIZE"
            elif not c["alt_path_attempted"]:
                c["alt_path_attempted"] = True
                state = "AWAIT_ALT_PATH"
            else:
                state = "FAILURE"
        elif state == "AWAIT_ALT_PATH":
            c["path"] = ask_user_for_path()
            state = "EXTRACT"
        elif state == "SUMMARIZE":
            proposal = propose_summary(c["text"])
            c["summary"] = proposal.summary
            state = "SUCCESS"

    return state, c
```

### Transition → code map

| From → To | Code location |
|-----------|---------------|
| READ → EXTRACT | `run_skill` branch `state == "READ"` |
| EXTRACT → VALIDATE | SCRIPT_OK path after `run_extract` |
| VALIDATE → SUMMARIZE | `valid_text` true branch |
| SUMMARIZE → SUCCESS | after `propose_summary` |

### Non-goals

- Not a Konvextra production runtime.
- pydantic used only as LangChain structured-output carrier.

## Suggested next steps

1. Test VALIDATE with 49-char text → AWAIT_ALT_PATH then FAILURE on second fail.
2. Test SCRIPT_FAIL → immediate FAILURE without LLM call.
3. Add timeout on subprocess extract.