# Skill conversion example: public skills → Konvextra formalization → code

This document shows how a public Cursor **`SKILL.md`** becomes a **formalized markdown** description (EFSM + mappings) and how that description maps to **executable structure** inside a Konvextra **worker** (EFSM) or **orchestrator** (DAG).

Abbreviated excerpts from third-party skills are for illustration only; see upstream repositories for full text and licenses.

---

## 1. Introduction

Public agent skills are mostly **procedure markdown**: frontmatter for discovery, phased workflows, checklists, and shell examples. That format is excellent for guiding an LLM in the editor, but it does not by itself establish **enforceable behavior**—who may transition to “done,” what observation counts as proof, or how dependencies between agents are scheduled.

The Konvextra model ([KONVEXTRA_AGENTS.md](../KONVEXTRA_AGENTS.md)) separates:

- **Orchestrators** — directed acyclic graphs `G = (V, E)` for inter-agent dependencies.
- **Workers** — extended finite-state machines `W = (S, C, Σ, Δ, s₀, F)` for intra-agent behavior, including reusable **skills** as sub-EFSMs `K`.

The project skill **`formalize-skill`** ([SKILL.md](../.cursor/skills/formalize-skill/SKILL.md)) bridges instruction markdown and that formal layer. The output is a sibling file **`<stem>-formalized.md`** (see [output-template.md](reference/output-template.md)) that you can implement in Python with an explicit **Δ**, using **LangChain** or **Strands** only for **DECIDE** states ([AI_AGENT_HARNESS.md](../AI_AGENT_HARNESS.md) §5).

---

## 2. Public skills landscape

Cursor and community repos converge on the same shape: a directory per skill with **`SKILL.md`** (YAML `name` + `description`, markdown body). Optional `scripts/`, `references/`, and `assets/` subfolders.

| Source | Link | Konvextra-relevant pattern |
|--------|------|----------------------------|
| Cursor cookbook | [dag-task-runner](https://github.com/cursor/cookbook/blob/main/.cursor/skills/dag-task-runner/SKILL.md) | JSON DAG, topological ranks, concurrent siblings → **orchestrator** |
| Cursor plugins | [cursor-sdk](https://github.com/cursor/plugins/tree/main/cursor-sdk/skills/cursor-sdk) | SDK integration, tools, external calls → **worker** tools + context |
| bluriesophos/cursorskills | [prove-it](https://github.com/bluriesophos/cursorskills/blob/main/prove-it/SKILL.md) | Verify-before-complete gates → **worker** / sub-skill **K** |
| Zuckuu/cursor-skills | [cursor-skills](https://github.com/Zuckuu/cursor-skills) | Agent Skills spec; 36-skill pack format | Frontmatter = discovery, not **Δ** |
| awesome-cursor-skills | [index](https://github.com/spencerpauly/awesome-cursor-skills) | Curated list | Same anatomy across ecosystem |

### Common SKILL.md anatomy

| Part | Typical content | Maps to (see [skill-component-map.md](reference/skill-component-map.md)) |
|------|-----------------|---------------------------------------------------------------------------|
| Frontmatter | `name`, `description`, optional `disable-model-invocation` | Skill id; initial framing in **c₀**; invocation policy |
| When to use / skip | Trigger phrases | Guards on **START** / parent invocation |
| Phased workflow | Step 1, Step 2, … | **Sₖ** and default transitions |
| Checklists | `- [ ]` progress | Fields in **Cₖ**; guards before leaving a state |
| Shell blocks | `python -m pytest …` | Events **SCRIPT_OK** / **SCRIPT_FAIL** |
| Output templates | Report format | **P(s, c)** for DECIDE states, not termination |
| Examples | Good vs bad behavior | Test traces for **Δ** |

**Recurring risk:** “Done!” without a trusted observation (KONVEXTRA §7). Formalization should name terminal states **Fₖ** and the evidence required to enter them.

---

## 3. Conversion pipeline (three layers)

```mermaid
flowchart LR
  subgraph layer1 [Instruction_layer]
    SkillMd["SKILL.md"]
  end
  subgraph layer2 [Formal_layer]
    Formalize["formalize-skill"]
    FormalMd["stem-formalized.md"]
  end
  subgraph layer3 [Executable_layer]
    Driver["Python_driver_delta"]
    Adapter["LangChain_or_Strands"]
    Runtime["DAG_vertex_or_worker_loop"]
  end
  SkillMd --> Formalize --> FormalMd
  FormalMd --> Driver
  Driver --> Adapter
  Driver --> Runtime
```

| Layer | Artifact | What it gives you |
|-------|----------|-------------------|
| 1 — Instruction | `SKILL.md` | Human and agent procedure; may be partially non-enforceable |
| 2 — Formal | `<stem>-formalized.md` | `K = (Sₖ, Cₖ, Σₖ, Δₖ, sₖ₀, Fₖ)`, tables, diagram, component map, gaps, reference code |
| 3 — Executable | Driver + adapter | Application-owned **Δ**; LLM proposals only where labeled DECIDE; deployed inside worker or orchestrator vertex |

**Informal summary** in every formalized file is the plain-language description of the skill after analysis—the bridge between layer 1 prose and layer 2 symbols.

In-repo worker-shaped output example: [examples/sample-skill-formalized.md](examples/sample-skill-formalized.md).

---

## 4. Applying formalize-skill

```text
/formalize-skill <path/to/SKILL.md> [optional-output.md]
```

Or attach **`@formalize-skill`** and give the path in chat.

| Step | Agent action |
|------|----------------|
| A–C | Read skill; build EFSM tables and skill-component mapping |
| D | **Mandatory HiTL:** user picks **LangChain** or **Strands** before implementation code |
| E–F | Write **`<stem>-formalized.md`** beside the input (unless override path given) |

The formalized markdown is the **contract** for implementation: transition table rows should map to branches in `delta` / `run_skill`.

---

## 5. Worker exemplar: `prove-it` (sub-EFSM K)

**Source:** [bluriesophos/cursorskills — prove-it](https://github.com/bluriesophos/cursorskills/blob/main/prove-it/SKILL.md)

**Konvextra role:** Reusable **verification sub-skill** **K** invoked by a parent **worker** **W** before **W** enters its own SUCCESS terminal—not an orchestrator.

### Abbreviated source excerpt

```yaml
---
name: prove-it
description: Before declaring any task complete, actually verify the outcome. ...
---
```

```markdown
### Step 1: Catch The Victory Lap
Before saying "Done!" ... STOP. You haven't verified yet.

### Step 2: Determine Verification Method
| Change Type | Verification |
| Bug fix     | Reproduce original bug, confirm fixed |

### Step 3: Actually Verify
python -m pytest tests/test_new_feature.py

### Step 4: Report With Evidence
Verified: ... How I verified: ... Got: ...
```

### Formalization sketch

Treat **`prove-it`** as **K** (not the whole coding worker):

```text
K = (Sₖ, Cₖ, Σₖ, Δₖ, sₖ₀, Fₖ)
```

| Symbol | Value |
|--------|--------|
| **Sₖ** | PRE_COMPLETE, SELECT_VERIFY_METHOD, RUN_VERIFY, REPORT_EVIDENCE, SUCCESS, FAILURE, UNVERIFIED_EXIT |
| **sₖ₀** | PRE_COMPLETE (entered when parent signals “implementation claimed complete”) |
| **Fₖ** | SUCCESS, FAILURE, UNVERIFIED_EXIT |
| **Cₖ** | change_type, verify_command, verify_stdout, verify_expected, evidence_report, checklist_flags |
| **Σₖ** | COMPLETE_CLAIMED, METHOD_SELECTED, VERIFY_PASS, VERIFY_FAIL, CANNOT_VERIFY, REPORT_DONE |

### Transition table (subset)

| From | Event / guard | Context update | To |
|------|---------------|----------------|-----|
| PRE_COMPLETE | COMPLETE_CLAIMED | reset checklist | SELECT_VERIFY_METHOD |
| SELECT_VERIFY_METHOD | METHOD_SELECTED | c.verify_command, c.verify_expected | RUN_VERIFY |
| RUN_VERIFY | VERIFY_PASS | c.verify_stdout := observation | REPORT_EVIDENCE |
| RUN_VERIFY | VERIFY_FAIL | — | FAILURE |
| RUN_VERIFY | CANNOT_VERIFY | — | UNVERIFIED_EXIT |
| REPORT_EVIDENCE | REPORT_DONE | c.evidence_report | SUCCESS |

**Guard principle:** No edge **PRE_COMPLETE → SUCCESS** on model text alone; SUCCESS requires **VERIFY_PASS** or the explicit **UNVERIFIED_EXIT** path (Example 2 in the skill: admit inability to verify).

### Skill component mapping (subset)

| Source section | EFSM role |
|----------------|-----------|
| Step 1 “STOP” | Guard on leaving PRE_COMPLETE |
| Step 2 table | SELECT_VERIFY_METHOD; maps change_type → command template |
| Step 3 shell | RUN_VERIFY; SCRIPT_OK/FAIL → VERIFY_PASS/FAIL |
| Step 4 template | REPORT_EVIDENCE; shapes user-visible output |
| Verification checklist | **Cₖ** bits; optional guard before REPORT_EVIDENCE |
| NEVER / ALWAYS lists | Document as non-admissible transitions in gaps |

### Gaps (instruction-only risks)

- “STOP” is prose unless the **parent worker** routes into **K** before any SUCCESS.
- Without `subprocess` / CI integration, verification remains aspirational.

### Embedding K in parent worker W

```mermaid
flowchart TB
  subgraph workerW [Worker_W]
    Build[BUILD_or_EDIT] --> Gate[Invoke_prove_it_K]
    Gate -->|SUCCESS| WorkerSuccess[WORKER_SUCCESS]
    Gate -->|FAILURE| WorkerFailure[WORKER_FAILURE]
    Gate -->|UNVERIFIED_EXIT| WorkerWarn[WORKER_SUCCESS_with_flag]
  end
  subgraph skillK [Sub_EFSM_prove_it_K]
    PRE_COMPLETE --> SELECT_VERIFY_METHOD --> RUN_VERIFY --> REPORT_EVIDENCE --> SUCCESS
    RUN_VERIFY --> FAILURE
    RUN_VERIFY --> UNVERIFIED_EXIT
  end
  Gate -.-> PRE_COMPLETE
```

### Reference code shape (parent + sub-skill)

The formalized `*-formalized.md` would include a `run_skill` loop (see [sample-skill-formalized.md](examples/sample-skill-formalized.md)). Parent **W** calls it as a function:

```python
def run_verify_skill(c, run_command):
    # Sub-EFSM K: same control states as transition table above.
    state = "PRE_COMPLETE"
    while state not in ("SUCCESS", "FAILURE", "UNVERIFIED_EXIT"):
        if state == "PRE_COMPLETE":
            state = "SELECT_VERIFY_METHOD"
        elif state == "SELECT_VERIFY_METHOD":
            # Deterministic mapping from change_type — not LLM termination.
            c["verify_command"] = pick_command(c["change_type"])
            state = "RUN_VERIFY"
        elif state == "RUN_VERIFY":
            exit_code, out = run_command(c["verify_command"])
            if c.get("cannot_verify"):
                state = "UNVERIFIED_EXIT"
            elif exit_code == 0 and output_matches(c, out):
                c["verify_stdout"] = out
                state = "REPORT_EVIDENCE"
            else:
                state = "FAILURE"
        elif state == "REPORT_EVIDENCE":
            c["evidence_report"] = format_report(c)
            state = "SUCCESS"
    return state, c


def coding_worker(task):
    # Outer worker W: implementation then mandatory verification gate.
    state = "BUILD"
    c = {"task": task, "change_type": "bug_fix"}
    while state not in ("WORKER_SUCCESS", "WORKER_FAILURE"):
        if state == "BUILD":
            c = implement(c)
            state = "GATE_VERIFY"
        elif state == "GATE_VERIFY":
            status, c = run_verify_skill(c, run_command)
            if status == "SUCCESS":
                state = "WORKER_SUCCESS"
            elif status == "UNVERIFIED_EXIT":
                c["verified"] = False
                state = "WORKER_SUCCESS"
            else:
                state = "WORKER_FAILURE"
    return state, c
```

**LangChain / Strands** appear only if **SELECT_VERIFY_METHOD** needs an LLM to choose among ambiguous verification strategies; for `prove-it`, the Step 2 table is largely deterministic.

---

## 6. Orchestrator exemplar: `dag-task-runner` (DAG G)

**Source:** [cursor/cookbook — dag-task-runner](https://github.com/cursor/cookbook/blob/main/.cursor/skills/dag-task-runner/SKILL.md)

**Konvextra role:** **Orchestrator** — decompose work into acyclic dependencies, schedule ready vertices, run subagents; optional parent-agent EFSM around the macro workflow.

### Abbreviated source excerpt

```yaml
---
name: dag-task-runner
description: Decompose a user's task into a DAG of subtasks and execute them with
  Cursor SDK local subagents in topological order, ...
---
```

```markdown
### Step 1 — Generate a DAG JSON
- Every `depends_on` must reference another task's `id`.
- No cycles. The runner rejects cyclic DAGs at parse time.

### Step 3 — Run the DAG
For each rank (Kahn topo-sort), launches ready tasks concurrently as local Cursor SDK agents.
Task states: PENDING -> RUNNING -> FINISHED/ERROR.
Failed task automatically skips all downstream dependents.
```

### Two levels of formalization

| Level | Mathematical object | What it models |
|-------|----------------------|----------------|
| **Macro** (parent skill workflow) | DAG **G** over `{decompose, init_canvas, run_dag, summarize}` | Steps 1–4 of the SKILL.md |
| **Micro** (inside `run_dag`) | DAG **G_task** from JSON `tasks[]` | Each `id` is a vertex; `depends_on` are edges |
| **Per JSON task** | Worker **W_task** with small EFSM | PENDING → RUNNING → FINISHED \| ERROR |

Do **not** encode repair loops as DAG back-edges (KONVEXTRA §4). The cookbook runner’s “skip dependents on failure” is an **orchestration guard**, not a retry cycle.

### Macro orchestrator DAG

```text
dependencies = {
    "decompose": set(),
    "init_canvas": {"decompose"},
    "run_dag": {"init_canvas"},
    "summarize": {"run_dag"},
}
```

Matches the illustrative pattern in [KONVEXTRA_AGENTS.md §4](../KONVEXTRA_AGENTS.md): local iteration stays **inside** a vertex (`run_dag` runs ranks and task workers), not as `test → repair` edges in the outer graph.

### Parent agent EFSM (wrapper around macro DAG)

Optional states for the agent executing the skill markdown:

| State | Intent |
|-------|--------|
| DECOMPOSE | Author DAG JSON (DECIDE: LLM) |
| PREP_RUN | Write JSON, `--init-only` canvas |
| EXECUTE_DAG | Invoke `run_dag.ts`; observe exit + results |
| SUMMARIZE | Chat summary + canvas link |
| ORCH_SUCCESS / ORCH_FAILURE | Terminals |

**C_orchestrator:** `dag_path`, `canvas_path`, `runner_exit_code`, `task_results` map.

### Micro DAG inside EXECUTE_DAG

Vertices = task `id` strings. Edge `(u, v)` iff `v` lists `u` in `depends_on`. Runner uses Kahn topological **ranks**; same-rank tasks run concurrently subject to file-write constraints in the skill.

Per-task worker (conceptual):

| State | Event |
|-------|--------|
| PENDING | ready when predecessors FINISHED |
| RUNNING | subagent spawned |
| FINISHED | observation: success + captured text |
| ERROR | timeout, upstream failure skip, or subagent error |

```mermaid
flowchart TB
  subgraph orch [Orchestrator_macro_DAG]
    GenDag[decompose] --> InitCanvas[init_canvas]
    InitCanvas --> RunDag[run_dag]
    RunDag --> Summarize[summarize]
  end
  subgraph insideRunDag [Inside_run_dag_vertex]
    Topo[topological_ranks]
    T1[taskWorker_t1]
    T2[taskWorker_t2]
    Topo --> T1
    Topo --> T2
  end
  RunDag -.-> Topo
```

### Executable mapping (Python illustration, not a TS port)

```python
from graphlib import TopologicalSorter

MACRO_DEPS = {
    "decompose": set(),
    "init_canvas": {"decompose"},
    "run_dag": {"init_canvas"},
    "summarize": {"run_dag"},
}


def run_macro_orchestrator(user_task, run_script):
    # Orchestrator: acyclic macro graph only.
    c = {"user_task": user_task, "dag_path": None, "results": None}
    for vertex in TopologicalSorter(MACRO_DEPS).static_order():
        if vertex == "decompose":
            c["dag_path"] = write_dag_json(decompose_to_dag(c["user_task"]))
        elif vertex == "init_canvas":
            run_script("run_dag.ts", ["--init-only", "--dag", c["dag_path"]])
        elif vertex == "run_dag":
            code, c["results"] = run_script("run_dag.ts", ["--dag", c["dag_path"]])
            if code != 0:
                return "ORCH_FAILURE", c
        elif vertex == "summarize":
            summarize_in_chat(c)
    return "ORCH_SUCCESS", c
```

Each **task vertex** inside `run_dag` is a separate **worker** invocation; that worker may embed **`prove-it`** **K** before reporting FINISHED to the runner.

### Anti-pattern link (KONVEXTRA vs cookbook)

| Pattern | Verdict |
|---------|---------|
| `repair → test → repair` as DAG edges | Breaks DAG scheduling story; use **EFSM inside** `repair_worker` vertex |
| Failed task skips dependents | Valid **orchestrator guard** on micro-DAG |
| Sibling tasks writing same file | Skill constraint; formalize as **mutual exclusion** on concurrent rank |

---

## 7. Composition: orchestrator + worker + skill

End-to-end scenario tying both exemplars:

1. User asks to decompose work → **`dag-task-runner`** macro orchestrator runs **decompose → … → run_dag**.
2. JSON task `implement_feature` runs a **worker** subagent that edits code (**BUILD** states in **W**).
3. Before the task worker reports FINISHED, it invokes **`prove-it`** **K** (`run_verify_skill`).
4. Micro-DAG runner marks task ERROR on verification FAILURE; **dependents are skipped** (cookbook caveat).

```mermaid
flowchart TB
  User[User_request] --> Orch[dag_task_runner_macro]
  Orch --> V1[task_vertex_research]
  Orch --> V2[task_vertex_implement]
  V2 --> W2[Worker_implement]
  W2 --> Kprove[prove_it_K]
  Kprove -->|SUCCESS| Fin[task_FINISHED]
  Kprove -->|FAILURE| Err[task_ERROR]
  Err --> Skip[dependents_skipped]
```

### Orchestrator vs worker decision table

| Signals in SKILL.md | Konvextra role | Formalize first |
|---------------------|----------------|-----------------|
| JSON graph, `depends_on`, topo sort, parallel ranks | **Orchestrator** `G` | Vertices, cycle rejection, readiness, skip-on-failure |
| Phased procedure, verify before “done”, shell proof | **Worker** / sub-skill **K** | **Δ**, guards, **Fₖ** evidence |
| **dag-task-runner** (both) | Macro DAG + per-task workers | Two formalizations, nested |
| **cursor-sdk** | Worker tools | Tools as **T**, observations in **Σ** |
| Frontmatter `description` only | Discovery | **c₀** framing, not executable **K** |

---

## 8. From formalized markdown to production

The `*-formalized.md` file is not a runtime. Production steps:

| Step | Action |
|------|--------|
| 1 | Implement **Δ** from the transition table; one test per guard |
| 2 | Bound retries and timeouts in **C** (harness: outer proposal attempts ≠ provider calls) |
| 3 | Keep LangChain/Strands on **DECIDE** only; authorize tools at dispatch boundary ([AI_AGENT_HARNESS.md](../AI_AGENT_HARNESS.md) §5–6) |
| 4 | For orchestrators, keep **G** acyclic; return status from vertices (SUCCESS vs complete) |
| 5 | For hooks, separate `should_act(event, state, c)` from **Δ** (KONVEXTRA §6) |

Regression examples in the harness doc: structured output without scope checks, LangGraph replay double-writes, Strands concurrent tool races.

---

## 9. Further reading

| Document | Use |
|----------|-----|
| [KONVEXTRA_AGENTS.md](../KONVEXTRA_AGENTS.md) | Full model: worker §2, context §3, DAG+EFSM §4, skills §7 |
| [AI_AGENT_HARNESS.md](../AI_AGENT_HARNESS.md) | Explicit **Δ**, LangChain/Strands adapters |
| [reference/efsm-model.md](reference/efsm-model.md) | Condensed symbols |
| [reference/skill-component-map.md](reference/skill-component-map.md) | SKILL.md → EFSM columns |
| [reference/output-template.md](reference/output-template.md) | Formalized file layout |
| [.cursor/skills/formalize-skill/SKILL.md](../.cursor/skills/formalize-skill/SKILL.md) | Conversion workflow |
| [examples/sample-skill-formalized.md](examples/sample-skill-formalized.md) | Complete in-repo formalized worker example |
| [CLAUDE_SKILL_EXAMPLE.md](CLAUDE_SKILL_EXAMPLE.md) | Claude Code procedure skills as `/formalize-skill` inputs (no `.claude/` in repo) |

To generate a formalized file for your own or vendored `SKILL.md`:

```text
/formalize-skill path/to/SKILL.md
```

Then implement the reference Python block and place **K** inside **W** or vertices inside **G** as in sections 5–7 above.