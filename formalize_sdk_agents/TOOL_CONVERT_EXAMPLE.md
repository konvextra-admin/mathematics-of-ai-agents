# Tool conversion example: tool spec → Konvextra formalization → worker Δ

This document shows how a **tool** (markdown spec or Python module) becomes a **formalized markdown** description (`X`, `O`, `Ω`) and how that maps to **executable structure**: a pure **T** at the boundary and **Δ** on the worker **W** that consumes observations. Mirrors [SKILL_CONVERT_EXAMPLE.md](SKILL_CONVERT_EXAMPLE.md).

Theory: [KONVEXTRA_AGENTS.md §5](../KONVEXTRA_AGENTS.md). Harness dispatch lessons: [AI_AGENT_HARNESS.md §5–6](../AI_AGENT_HARNESS.md).

---

## 1. Introduction

Frameworks often expose **tools** as decorators or JSON schemas for LLM tool-calling. Konvextra separates:

- **T** — the external operation with typed input **X** and outcome **O** (and optional environment **Ω**).
- **Δ** — the worker rule that, given event **eₜ** carrying **o**, chooses `(sₜ₊₁, cₜ₊₁)`.

The project skill **`formalize-tool`** ([SKILL.md](../.cursor/skills/formalize-tool/SKILL.md)) bridges a tool source file and that formal layer. Output: **`<stem>-formalized.md`** ([output-template-tool.md](reference/output-template-tool.md)).

The canonical pedagogical example is **`read_document`**, lifted from KONVEXTRA §5 and §3 (summarize worker).

---

## 2. Tool landscape (frameworks vs Konvextra)

| Source pattern | Typical artifact | Konvextra role |
|----------------|------------------|----------------|
| LangChain `@tool` / `StructuredTool` | Python function + schema | **X** / **O** from args and return; register only at authorized dispatch |
| Strands `@tool` | Executor function | Same; outer **Δ** owns state |
| Cursor agent tools | Built-in Read, Shell, … | **T** with host-enforced policy; still separate **Δ** in custom workers |
| Plain Python callable | `def read_document(path)` | Preferred migration surface |

**Recurring risk:** a tool that mutates `context["state"]` or treats read failure as success ([KONVEXTRA §5 bad example](../KONVEXTRA_AGENTS.md)). Formalization flags these as **gaps** and splits **T** from **Δ**.

---

## 3. Conversion pipeline (three layers)

```mermaid
flowchart LR
  subgraph layer1 [Spec_layer]
    ToolMd["tool.md_or_module.py"]
  end
  subgraph layer2 [Formal_layer]
    Formalize["formalize-tool"]
    FormalMd["read_document-formalized.md"]
  end
  subgraph layer3 [Executable_layer]
    Timpl["read_document_X_to_O"]
    Delta["worker_delta"]
    LC["LangChain_DECIDE_only"]
  end
  ToolMd --> Formalize --> FormalMd
  FormalMd --> Timpl
  FormalMd --> Delta
  Delta --> LC
```

| Layer | Artifact | What it gives you |
|-------|----------|-------------------|
| 1 — Spec | Markdown parameters / `.py` body | Intended API and side effects |
| 2 — Formal | `*-formalized.md` | **X**, **O**, **Ω**, purity, mapping table, worker usage |
| 3 — Executable | `T` + **Δ** | Testable tool; state transitions only in worker driver |

Exemplar: [examples/sample-tool-formalized.md](examples/sample-tool-formalized.md) when present.

---

## 4. Applying formalize-tool

```text
/formalize-tool path/to/tool.md
/formalize-tool path/to/read_document.py
```

| Step | Agent action |
|------|----------------|
| A | Ingest spec; extract inputs, return shape, side effects |
| B | Tool spec: **X**, **O**, **Ω**, idempotency |
| C | Tool component mapping ([tool-component-map.md](reference/tool-component-map.md)) |
| D | **Mandatory HiTL:** LangChain vs Strands for **DECIDE** integration |
| E–F | Write **`<stem>-formalized.md`** beside input |

---

## 5. Exemplar: `read_document` bad vs good

### Bad example — tool owns control flow (KONVEXTRA §5)

```python
def read_document(path, context):
    try:
        context["text"] = read_text(path)
        context["state"] = "SUMMARIZE"
    except OSError:
        context["state"] = "DONE"
```

Problems:

- **T** mutates worker **state** and conflates read failure with terminal success.
- **O** is implicit in context side effects.
- Cannot unit-test the read without running **Δ**.

### Good example — explicit outcome; **Δ** assigns state

```python
def read_document(path):
    # Returns outcome only; worker applies Δ.
    try:
        return {"ok": True, "text": read_text(path)}
    except OSError:
        return {"ok": False, "text": None}


def apply_read_observation(state, context, outcome):
    # Worker-side Δ branch for TOOL_RESULT event.
    if outcome["ok"]:
        context["text"] = outcome["text"]
        return "SUMMARIZE", context
    return "FAILURE", context
```

Formal symbols:

| Symbol | `read_document` |
|--------|-----------------|
| **X** | `{ path: str }` |
| **O** | `{ ok: bool, text: str \| None }` |
| **Ω** | Unchanged for read-only text file (simplified); writes would return `ω′` |
| **Δ** | Maps **O** → `SUMMARIZE` or `FAILURE`; never `DONE` on `ok=False` |

### Summarize worker context (KONVEXTRA §3 table)

| Step | Control state | Worker context | External op |
|------|---------------|----------------|-------------|
| PLAN | PLAN | question | LLM proposes read |
| READ | READ | question, path | **T**(`path`) → **o** |
| SUMMARIZE | SUMMARIZE | question, text | LLM with `P(s,c)` |
| SUCCESS | SUCCESS | + summary | — |

```mermaid
flowchart LR
  PLAN[PLAN] -->|permitted path| READ[READ]
  READ --> T[read_document_T]
  T -->|ok| SUM[SUMMARIZE]
  T -->|not ok| FAIL[FAILURE]
  SUM --> OK[SUCCESS]
```

**Guard principle:** trusted `allowed_path` in **c** (task scope), not model-chosen path alone ([KONVEXTRA §3 example](../KONVEXTRA_AGENTS.md)).

---

## 6. LangChain: embedding tool in **Δ** (not inside autonomous agent)

Public pattern today: define a LangChain tool for schema/documentation, but **do not** let an autonomous agent loop call it without authorization.

### Anti-pattern

```python
# LLM with read_document registered — dispatches without worker guards.
agent = create_react_agent(model, tools=[read_document])
agent.invoke({"messages": [question]})
```

The model may propose reads outside task scope; checking the final message does not prevent the read ([AI_AGENT_HARNESS.md §6](../AI_AGENT_HARNESS.md)).

### Konvextra-aligned pattern

```python
from langchain_openai import ChatOpenAI


def read_document_tool(path):
    # Pure T at boundary — same as good example above.
    return read_document(path)


def propose_read(planner, question):
    # DECIDE at PLAN: structured proposal only.
    class ReadProposal(BaseModel):
        tool: str
        path: str
    proposal = planner.invoke({"question": question})
    return proposal


def delta_plan(state, context, proposal, allowed_path):
    # Trusted Δ: authorize before invoking T.
    if (
        state == "PLAN"
        and proposal.tool == "read_document"
        and proposal.path == allowed_path
    ):
        context["path"] = allowed_path
        return "READ", context
    return "FAILURE", context


def run_summarize_worker(question, allowed_path):
    model = ChatOpenAI(model=os.environ["OPENAI_MODEL"])
    planner = model.with_structured_output(ReadProposal, method="json_schema", strict=True)
    state = "PLAN"
    context = {"question": question}
    while state not in ("SUCCESS", "FAILURE"):
        if state == "PLAN":
            proposal = propose_read(planner, question)
            state, context = delta_plan(state, context, proposal, allowed_path)
        elif state == "READ":
            outcome = read_document_tool(context["path"])
            state, context = apply_read_observation(state, context, outcome)
        elif state == "SUMMARIZE":
            # Second DECIDE — omit pydantic detail in formalized output per project style.
            summary = model.invoke(
                {"question": context["question"], "text": context["text"]}
            ).content
            if summary and summary.strip():
                context["summary"] = summary
                state = "SUCCESS"
            else:
                state = "FAILURE"
    return state, context
```

**Embedding rule:** LangChain supplies **proposals** at **DECIDE** states; **`read_document_tool`** runs only when **Δ** transitions to **READ** after `A_allowed` / path guard passes.

Strands mirror: `Agent(..., tools=[])` + `structured_output_model` for proposals; invoke plain **T** from **Δ** ([AI_AGENT_HARNESS.md §5](../AI_AGENT_HARNESS.md)).

---

## 7. Tool component mapping (subset)

| Source section | Formal role |
|----------------|-------------|
| Parameter table / function args | **X** schema |
| Return description | **O** schema |
| “Updates state” / mutates globals | **Gap** — move to **Δ** |
| Idempotency note | **Ω** / replay policy |
| Error handling | **O** variants (`ok=False`) |
| LangChain decorator | Discovery for model; dispatch still via **Δ** |

---

## 8. Tool vs hook vs MCP (decision table)

| Need | Component | Formalize |
|------|-----------|-----------|
| Fetch file bytes / query DB row | Tool **T** | formalize-tool |
| Block MCP delete at editor boundary | Hook **H** | formalize-hook |
| Enumerate server tools + task scope | MCP **M** + policy | formalize-mcp-server |
| Multi-step validate-and-retry procedure | Skill **K** | formalize-skill |

---

## 9. From formalized markdown to production

| Step | Action |
|------|--------|
| 1 | Unit-test **T** for success, missing file, empty file |
| 2 | Unit-test **Δ** branches with mocked **O** |
| 3 | Integration-test path guard with wrong `allowed_path` |
| 4 | If using LangChain tools in the catalog, wrap every call site in `permitted_call` |
| 5 | Document **Ω** for writes (dedupe on replay) |

---

## 10. Further reading

| Document | Use |
|----------|-----|
| [KONVEXTRA_AGENTS.md §5](../KONVEXTRA_AGENTS.md) | Tool definition, `ReadOutcome` pattern |
| [KONVEXTRA_AGENTS.md §3](../KONVEXTRA_AGENTS.md) | Summarize worker walkthrough |
| [COMPONENTS.md](COMPONENTS.md) | **W** composition |
| [reference/tool-model.md](reference/tool-model.md) | **T : X × Ω → O × Ω** |
| [reference/tool-component-map.md](reference/tool-component-map.md) | Spec → formal columns |
| [.cursor/skills/formalize-tool/SKILL.md](../.cursor/skills/formalize-tool/SKILL.md) | Workflow |

```text
/formalize-tool path/to/your_tool.py
```

Implement **T** and **Δ** from the transition usage section of the formalized file.