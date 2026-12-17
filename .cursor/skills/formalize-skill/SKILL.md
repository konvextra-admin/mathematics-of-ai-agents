---
name: formalize-skill
description: Rewrites a Cursor skill markdown file into a Konvextra EFSM formalization with state/transition tables, skill-component mappings, and an annotated LangChain or Strands reference implementation. Use with /formalize-skill, when the user asks to formalize a skill, EFSM skill model, or Konvextra mapping of SKILL.md.
disable-model-invocation: true
---

# formalize-skill

Transforms an input **skill markdown** (typically `SKILL.md`) into **`<input-stem>-formalized.md`** beside the input file.

Mathematical model: [KONVEXTRA_AGENTS.md](../../../KONVEXTRA_AGENTS.md). Deep reference: [reference.md](reference.md) and [formalize_sdk_agents/](../../../formalize_sdk_agents/).

## Invocation

```text
/formalize-skill <path/to/skill.md> [optional-output-filename.md]
```

- Default output: same directory as input, `<stem>-formalized.md` (e.g. `my-skill.md` → `my-skill-formalized.md`).
- Read the input file completely before writing output.
- Do not commit unless the user asks.

## Workflow progress

Copy and check off:

```text
- [ ] A. Ingest input skill markdown
- [ ] B. Build EFSM (S, C, Σ, Δ, s0, F)
- [ ] C. Write skill component mapping table
- [ ] D. HiTL — user chooses LangChain or Strands (mandatory before code)
- [ ] E. Write annotated reference implementation
- [ ] F. Write <stem>-formalized.md using output template
```

---

## Phase A — Ingest and normalize

1. Parse YAML frontmatter (`name`, `description`, optional flags).
2. Extract headings, workflows, checklists, conditionals, script/tool/MCP/hook mentions, output templates, examples.
3. Label each block:
   - **Executable:** scripts with exit codes, validation rules, retry bounds, explicit user prompts, run commands.
   - **Instruction-only:** prose that relies on the model to self-certify completion (KONVEXTRA §7 bad pattern).

Record instruction-only regions for the **Gaps** section.

---

## Phase B — EFSM construction

Treat the skill as sub-EFSM **K = (Sₖ, Cₖ, Σₖ, Δₖ, sₖ₀, Fₖ)**. See [efsm-model.md](../../../formalize_sdk_agents/reference/efsm-model.md).

Produce in the output file:

1. **Tuple** with listed states, context fields, events, initial and terminal states.
2. **State inventory table** — intent, context read/write, admissible events.
3. **Transition table** — `(from, event/guard, context update, to)`.
4. **Context model table** — each field classified as worker / external / included in `P(s,c)` for LLM calls.
5. **Mermaid** `flowchart` diagram (LR), with guards on edges where needed.

Rules:

- **Guards are trusted code or observations**, not free-form model termination.
- Name **DECIDE** states where LLM proposals are allowed; other states are deterministic given `c`.
- Cycles (retries) stay **inside** K; do not encode retry loops as an outer DAG cycle unless the input skill is an orchestrator (rare).
- If the procedure is iterative (repeat until pass / repair), align states with PLAN / IMPLEMENT / EVALUATE where possible and add a **Goal-directed specification (W_G) overlay** subsection when the skill is a refinement fragment. Gap-list missing **B** (budget / max attempts). See [goal-directed-efsm.md](../../../formalize_sdk_agents/reference/goal-directed-efsm.md).

Use [skill-component-map.md](../../../formalize_sdk_agents/reference/skill-component-map.md) while assigning states.

---

## Phase C — Skill component mapping

Required table: every major section of the **source** skill → EFSM role. Use the canonical rows in skill-component-map.md; add one row per input heading or workflow block.

---

## Phase D — Human-in-the-loop framework gate (mandatory)

**Stop. Do not generate the Reference implementation section until the user chooses.**

Use **AskQuestion**:

- **Title:** Implementation framework
- **Question:** Which SDK should the annotated reference implementation use?
- **Options:**
  - **LangChain (Recommended)** — structured `invoke` per DECIDE transition; fits skills with discrete proposal steps.
  - **Strands** — `Agent` + `structured_output_model` per proposal inside an outer EFSM driver ([AI_AGENT_HARNESS.md §5](../../../AI_AGENT_HARNESS.md)).

If the user already stated a framework in the same turn before you asked, still confirm with AskQuestion unless they explicitly said to skip the gate.

Record the choice in **Provenance**.

---

## Phase E — Annotated reference implementation

Generate **one** Python module suggestion in the formalized markdown.

### Code style (required)

- **No nested functions** in the EFSM driver.
- **No type hints** on the driver functions you author (framework schema classes for LangChain/Strands structured output are allowed).
- **CoT reasoning in comments** inside functions (why this guard, which transition).
- Outer loop explicitly implements **Δ**; LLM only in DECIDE states.

### LangChain pattern

After user selects LangChain, include annotated code following:

```python
import os

from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

# Framework schema — not application logic.


class Proposal(BaseModel):
    action: str = Field(description="Skill-specific proposal fields...")


def propose(context_bundle):
    # DECIDE at state S_DECIDE: model proposes; Δ validates elsewhere.
    model = ChatOpenAI(model=os.environ["OPENAI_MODEL"], timeout=30, max_retries=0)
    planner = model.with_structured_output(Proposal, method="json_schema", strict=True)
    return planner.invoke(context_bundle)


def delta(state, c, event):
    # Central transition rule for skill K — mirror transition table rows.
    ...
    return next_state, c


def run_skill(task_input, ...):
  # Step through s0; call propose only in DECIDE states.
    state = "INITIAL"
    c = {"task": task_input}
    while state not in ("SUCCESS", "FAILURE"):
        ...
    return state, c
```

Adapt `Proposal` fields to the skill. Map each `delta` branch to a transition table row id.

### Strands pattern

After user selects Strands:

```python
import os

from strands import Agent
from strands.models.openai import OpenAIModel
from pydantic import BaseModel, Field


class Proposal(BaseModel):
    action: str = Field(description="Skill-specific proposal fields...")


def propose(prompt):
    # DECIDE: fresh agent per proposal; worker owns history via c.
    model = OpenAIModel(
        model_id=os.environ["OPENAI_MODEL"],
        client_args={
            "api_key": os.environ["OPENAI_API_KEY"],
            "timeout": 30,
            "max_retries": 0,
        },
    )
    agent = Agent(model=model, tools=[], callback_handler=None)
    result = agent(prompt, structured_output_model=Proposal)
    return result.structured_output


def delta(state, c, event):
    ...
    return next_state, c


def run_skill(task_input, ...):
    state = "INITIAL"
    c = {"task": task_input, "attempts": 0}
    while state not in ("SUCCESS", "FAILURE"):
        ...
    return state, c
```

Note in output: outer loop counts **proposal attempts**; Strands may use multiple provider calls per proposal.

### Transition → code map

Add a table linking each transition row to function names or comment tags in the snippet.

### Non-goals (always include)

- Not a production Konvextra runtime or generic EFSM engine.
- Illustrative migration target; guards and tests must be completed for production.
- Do not register live tools on the inner LangChain/Strands agent without per-call authorization.

---

## Phase F — Write output file

Follow section order in [output-template.md](../../../formalize_sdk_agents/reference/output-template.md).

1. Provenance (paths, date, framework choice)
2. Informal summary
3. EFSM specification (tuple, tables, diagram, context model)
4. Skill component mapping
5. Gaps and instruction-only risks
6. Reference implementation (chosen framework)
7. Suggested next steps (guard tests, retry bounds, hook predicates)

Write to **`<input-stem>-formalized.md`** unless the user gave an override path.

For production modules, the user may run `/synthesize-skill <formalized.md> --framework langchain|strands` ([synthesize-skill](../../synthesize-skill/SKILL.md)).

Quality check before finishing:

- Every major source section appears in the mapping table.
- Every DECIDE state has a corresponding `propose` use.
- Terminal states require stated evidence from the source skill where applicable.
- Mermaid diagram matches the transition table.

## Example

Input/output shape: [sample-skill.md](../../../formalize_sdk_agents/examples/sample-skill.md) → [sample-skill-formalized.md](../../../formalize_sdk_agents/examples/sample-skill-formalized.md).

Claude Code procedure shape (fixture, not `.claude/` install): [claude-verified-change-skill.md](../../../formalize_sdk_agents/examples/claude-verified-change-skill.md) → [claude-verified-change-skill-formalized.md](../../../formalize_sdk_agents/examples/claude-verified-change-skill-formalized.md). Narrative: [CLAUDE_SKILL_EXAMPLE.md](../../../formalize_sdk_agents/CLAUDE_SKILL_EXAMPLE.md).

End-to-end conversion narrative with public skills (worker + orchestrator): [SKILL_CONVERT_EXAMPLE.md](../../../formalize_sdk_agents/SKILL_CONVERT_EXAMPLE.md).

All four Konvextra component types (skill, hook, tool, MCP) and the shared pipeline: [COMPONENTS.md](../../../formalize_sdk_agents/COMPONENTS.md).

## EFSM ↔ skill quick reference

| EFSM | Skill markdown |
|------|------------------|
| Sₖ | Workflow stages, branches |
| Cₖ | Inputs, counters, observations, checklist flags |
| Σₖ | Script exit, tool results, user replies, validation events |
| Δₖ | Steps + guards + retries |
| sₖ₀ | First workflow step |
| Fₖ | Success / failure / abort criteria |
| Hooks | Side effects with guards; do not own next state (KONVEXTRA §6) |

For orchestrator-level skills (multiple agents), note a **DAG** for inter-skill dependencies and keep retry cycles inside each vertex EFSM (KONVEXTRA §4).