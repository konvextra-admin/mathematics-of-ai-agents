# Konvextra Agents

At [Konvextra](https://www.konvextra.com), we use a mathematical model to reason about how agents behave and how they interact with one another. The model is independent of the underlying LLM or agent framework.

The motivation is relatively simple: defining what an agent has access to is not the same as defining how it behaves.

## Quick Summary

There are two fundamental agent types in our model:

| Agent type | Mathematical abstraction | Purpose |
|---|---|---|
| **ORCHESTRATOR** | Directed Acyclic Graph (DAG) | Composition of agents |
| **WORKER** | Extended Finite-State Machine (EFSM) | Behavior of an individual agent |

We develop additional subtypes internally. Context is part of a worker's extended state, and we distinguish it from external information and the context supplied to an LLM. We also distinguish between tools, hooks, skills and MCP servers based on their computational roles.

## Konvextra Core Agent Features

We are building Konvextra Workspace and Studio around the following capabilities:

1. Migrate existing agents from LangChain, Strands and other frameworks, with support for improving their reliability.
2. Build agent pipelines directly from natural language queries.
3. Migrate existing tools, hooks, skills and MCP server integrations.
4. Use prebuilt agents for common tasks involving web content, files and databases.

## Mathematical Theory

The following is an overview of the mathematical foundations of our agent model. These concepts are framework-independent. The examples are illustrative and do not describe our internal implementation. The Python snippets use ordinary language constructs and hypothetical application functions; they are not an SDK, a production runtime or a complete implementation. The comparisons isolate specific properties rather than claiming that a particular framework is inherently inferior.

### 1. Orchestrators (DAGs)

An orchestrator defines dependencies between agents. We represent it as a directed graph:

```text
G = (V, E)
E ⊆ V × V
```

V is the set of vertices and E is the set of directed edges. Each vertex represents an agent invocation, and an edge (u, v) indicates that v depends on u.

In our model, the graph is strictly acyclic. There exists a topological ordering π of the vertices such that:

```text
∀ (u, v) ∈ E : π(u) < π(v)
```

For example, consider a research pipeline:

```mermaid
flowchart LR
    A[Research question] --> B[Collect sources]
    A --> C[Analyze data]
    B --> D[Generate report]
    C --> D
```

Source collection and data analysis can execute concurrently if their inputs and compute resources are available. In this example, report generation requires both results.

#### Example: Making dependencies explicit

Suppose the report requires both collected sources and analyzed data. The two inputs to report generation are independent of one another.

**Bad example — implicit dependencies**

```python
sources = collect_sources(question)
analysis = analyze_data(question)
report = generate_report(sources, analysis)
```

This code can be correct, but the sequence imposes an unnecessary ordering between source collection and data analysis. The dependencies are implicit in the surrounding code.

**Formalized example — explicit DAG**

```python
# Each entry maps a vertex to its prerequisite vertices.
dependencies = {
    "question": set(),
    "sources": {"question"},
    "analysis": {"question"},
    "report": {"sources", "analysis"},
}
```

Python's standard library provides a useful way to inspect this structure:

```python
from graphlib import TopologicalSorter

sorter = TopologicalSorter(dependencies)
sorter.prepare()  # Raises CycleError if the graph contains a cycle.
assert set(sorter.get_ready()) == {"question"}
sorter.done("question")
assert set(sorter.get_ready()) == {"sources", "analysis"}
sorter.done("sources")
assert not sorter.get_ready()  # Report is still waiting for analysis.
sorter.done("analysis")
assert set(sorter.get_ready()) == {"report"}
```

**Why this is better:** The dependency structure can be inspected independently of the computations. A cycle can be rejected before execution, and a scheduler can identify independent work without inferring it from source code. `TopologicalSorter` demonstrates readiness, not actual concurrent execution or successful completion.

For example, if source collection takes 4 seconds, data analysis takes 6 seconds and report generation takes 2 seconds, sequential execution takes 12 seconds. With sufficient compute and negligible overhead, the DAG permits an execution time of max(4, 6) + 2 = 8 seconds. This is an illustrative calculation, not a performance benchmark.

### 2. Workers (EFSMs)

A worker describes the behavior of an individual computation. Unlike an orchestrator, a worker can revisit previous control states.

A simplified representation of an EFSM is:

```text
W = (S, C, Σ, Δ, s₀, F)
```

| Symbol | Meaning |
|---|---|
| S | Finite set of control states |
| C | Domain of extended context values |
| Σ | Set of events |
| Δ | Transition rule |
| s₀ | Initial control state |
| F | Set of terminal control states |

At time t, the configuration of a worker consists of its current control state and context:

```text
zₜ = (sₜ, cₜ)
```

Given an admissible event eₜ, a deterministic transition can be expressed as:

```text
(sₜ₊₁, cₜ₊₁) = Δ(sₜ, cₜ, eₜ)
```

The set of control states is finite, but the domain of context values need not be. An LLM response or a tool result can provide an event or observation used in a transition.

Consider a coding agent that modifies code and tests the result:

```mermaid
flowchart LR
    A[Modify code] --> B[Run tests]
    B --> C{Evaluate results}
    C -->|Pass| D[Success]
    C -->|Fail and retry permitted| A
    C -->|Fail and retry unavailable| E[Failure]
```

The agent can return to the same control state with different code and test results in its context. This distinction between the control state and the context is central to the EFSM abstraction. We examine how context relates to LLM calls and external information in Section 3.

#### Example: Making a repair loop explicit

**Bad example — model-directed termination**

```python
while True:
    reply = ask_model("Fix the bug or tell me when it is fixed.")
    if reply == "DONE":
        break
    apply_patch(reply)
```

The model decides when the task is complete. There is no independent test result, explicit failure outcome or retry limit. The loop can terminate with incorrect code or continue indefinitely.

**Formalized example — EFSM with observable outcomes**

```python
def repair_worker(code, max_attempts=3):
    state = "REPAIR"
    attempts = 0
    passed = False

    while state not in {"SUCCESS", "FAILURE"}:
        if state == "REPAIR":
            if attempts >= max_attempts:
                state = "FAILURE"
            else:
                code = propose_repair(code)
                attempts += 1
                state = "TEST"
        elif state == "TEST":
            passed = run_tests(code)  # Trusted Boolean observation.
            state = "EVALUATE"
        elif state == "EVALUATE":
            state = "SUCCESS" if passed else "REPAIR"

    return state, code, attempts
```

Here the control state is `state`, and the extended context includes `code`, `attempts` and `passed`. The model proposes a repair but does not choose the next control state.

**Why this is better:** Under the assumptions that each operation returns and the test function reports honestly, success requires a passing test on the returned code, and the number of repair attempts is bounded. A test failure and an exhausted budget are no longer confused with success. This does not prove the code is bug-free; the result is only as strong as the tests. Production implementations also need explicit handling of exceptions and timeouts.

#### Goal-directed workers (W_G)

Many agents implement **plan → implement → evaluate** refinement: the same finite control states recur while the extended context changes. We make the goal and acceptance explicit:

```text
W_G = (S, C, Σ, Δ, s₀, F, G, E, B)
```

| Extension | Role |
|-----------|------|
| **G** | Goal specification |
| **E** | Evaluation function (diagnostics **y**) |
| **B** | Budget and termination constraints |

A common macro-state set is `S = { PLAN, IMPLEMENT, EVALUATE, SUCCESS, FAILURE }`. Context at iteration t may be written as `c_t = (g, p_t, x_t, y_t, h_t, b_t)` for goal, plan, candidate solution, evaluation, history and remaining budget. Revisiting `PLAN` does not reset the computation: `(PLAN, c_t) ≠ (PLAN, c_{t+1})` when history or candidates have changed.

Separate **evaluation** from **acceptance**. Let `y = E(x, g)` and `A(y, g) ∈ {0, 1}`. Rich diagnostics can accompany rejection.

At **EVALUATE**, a typical branch is:

```text
Δ(EVALUATE, c, e) =
  SUCCESS   if A(y, g) = 1
  PLAN      if A(y, g) = 0 and budget allows another iteration
  FAILURE   otherwise
```

This pattern models iterative search over artifacts; it does **not** guarantee improvement of a scalar objective on every step (oscillation, stagnation and wrong metrics are real risks). Optional safeguards include retaining the best-known candidate, stagnation thresholds and hard caps on iterations or cost. See [formalize_sdk_agents/reference/goal-directed-efsm.md](formalize_sdk_agents/reference/goal-directed-efsm.md) for transition tables, an optimization analogy and formalization guidance. Related pitfalls: [PROBLEM_WITH_AGENTS.md](PROBLEM_WITH_AGENTS.md), harness behavior in [AI_AGENT_HARNESS.md](AI_AGENT_HARNESS.md).

**Subsuming evolutionary algorithms and meta-learning.** Population-based evolutionary algorithms, gradient-based meta-learning (inner task adaptation plus outer meta-parameter updates), and non-gradient meta-learning (prompt search, Bayesian optimization, evolutionary tuning of hyperparameters) all instantiate the same **W_G** macro loop: they differ in what **x** and **h_t** contain and in whether **P** / **I** are selection and variation, gradient steps, or model proposals—not in the PLAN → IMPLEMENT → EVALUATE shape with **E**, **A**, and **B**. Harness improvement over successive specifications ℋ_n is another outer loop of this form with trusted evaluation and acceptance; it is unrelated to genetic “evolution” of individuals. Details: [goal-directed-efsm.md — Evolutionary algorithms and meta-learning](formalize_sdk_agents/reference/goal-directed-efsm.md#evolutionary-algorithms-and-meta-learning-specializations).

**Learning paradigms (supervised through RL).** The same skeleton subsumes standard training loops when **θ** is the artifact and **IMPLEMENT** is a trusted optimizer or environment step. Extended write-up: [konvextra_ml_analysis](konvextra_ml_analysis/README.md) (risk minimization, paradigm table, ImageNet / RLHF examples, autodiff through agent components, CartPole classic RL vs weight-space agents).

### 3. Context, External Context and LLMs

Context is not an auxiliary feature of an agent. In an EFSM, the current control state tells us *where* execution is, while the extended context tells us *what* the worker knows, has observed and is working on. Two invocations of the same worker can occupy the same control state and behave differently because their contexts differ.

There are three distinct notions of context worth separating:

| Concept | Notation | Example |
|---|---|---|
| Worker context | cₜ ∈ C | Task, intermediate results, observations and counters |
| External context | xₜ ∈ X_ext | Documents, database records and other externally stored information |
| LLM context | mₜ ∈ M | Instructions, task, selected observations and available tool descriptions provided for a particular model call |

The worker context is the extended state of the EFSM. External context is information outside that local state; a tool may retrieve part of it and return an observation. The LLM context is the information actually presented to the model at a particular invocation. These are logical distinctions, not requirements that the information reside in three physically separate stores.

For example, the agent may have access to a million database records, have retrieved three records into its worker context, and provide only one of those records to the model for its next decision. Access to information does not imply that the information is present in the model's context window or that it is authorized for a particular task.

We can describe the model input and decision as follows:

```text
mₜ = P(sₜ, cₜ)
aₜ ∼ πθ(· | mₜ)
```

P is an illustrative context selection function. It constructs the model input from the current state and worker context; fixed model instructions and tool descriptions can also be included. πθ is the decision policy of the LLM, and aₜ is a proposed action. This notation allows for stochastic decisions; a deterministic model is a special case.

If the proposal calls a tool, the tool can interact with the external environment (including external context). A successful call returns an observation oₜ:

```text
(oₜ, ωₜ₊₁) = T(aₜ, ωₜ)
(sₜ₊₁, cₜ₊₁) = Δ(sₜ, cₜ, eₜ)
```

Here ωₜ denotes the external environment (which includes xₜ), and eₜ is an admissible event carrying the relevant proposal, outcome or failure. The transition determines how the worker's context and control state evolve. For simplicity, the tool equation represents a completed deterministic call; real calls can fail or have nondeterministic outcomes.

```mermaid
flowchart LR
    C[Worker context] --> P[Select model context]
    P --> L[LLM]
    L --> A[Proposed action]
    A --> G{Permitted?}
    G -->|Yes| T[Tool call]
    G -->|No| U[Worker transition]
    X[External context] <--> T
    T --> O[Observation]
    O --> U
    U --> C
```

The diagram shows one tool-calling iteration. A worker can also use model output without calling a tool, or perform a deterministic transition without invoking an LLM at all. Information returned from external systems is data, not automatically a trusted instruction or a grant of authority.

#### Example 1: Summarizing a document using external context

Suppose the user requests a summary of a particular document. The document is stored externally and is not initially part of the worker's context.

**Bad example — treating the model's context as the entire agent**

```python
reply = ask_model(question, all_documents)
```

This approach assumes all documents are appropriate to expose to the model and leaves no explicit record of which document was retrieved or whether retrieval succeeded. A more elaborate prompt may improve model behavior but does not establish those properties.

**Formalized example — an LLM, an external read tool and an EFSM**

The following example is standalone Python. `model` simulates two LLM calls so we can reason about the worker without an API key or a particular model provider. `documents` represents an external store.

```python
documents = {
    "report.txt": "Revenue increased by 10% during the quarter.",
    "private.txt": "Confidential personnel records.",
}


def read_document(path):
    return documents[path]  # Read-only external context operation.


def model(stage, view):
    # A deterministic stand-in for an LLM.
    if stage == "PLAN":
        return {"tool": "read_document", "path": "report.txt"}
    return "Quarterly revenue increased by 10%."


def summarize_worker(question, model, read):
    state = "PLAN"
    c = {"question": question}
    allowed_path = "report.txt"  # Trusted task scope, not model output.

    while state not in {"SUCCESS", "FAILURE"}:
        if state == "PLAN":
            proposal = model(state, {"question": c["question"]})
            if proposal == {"tool": "read_document", "path": allowed_path}:
                c["path"] = allowed_path
                state = "READ"
            else:
                state = "FAILURE"
        elif state == "READ":
            try:
                c["text"] = read(c["path"])
                state = "SUMMARIZE"
            except (KeyError, OSError):
                state = "FAILURE"
        elif state == "SUMMARIZE":
            # Only the selected observation and task enter this call.
            view = {"question": c["question"], "text": c["text"]}
            summary = model(state, view)
            if isinstance(summary, str) and summary.strip():
                c["summary"] = summary
                state = "SUCCESS"
            else:
                state = "FAILURE"

    return state, c


status, context = summarize_worker(
    "Summarize report.txt", model, read_document
)
assert status == "SUCCESS"
assert context["summary"] == "Quarterly revenue increased by 10%."
```

The execution evolves as follows:

| Step | Control state | Worker context | LLM context / external operation |
|---|---|---|---|
| 0 | PLAN | Question | Model receives question and proposes a read |
| 1 | READ | Question, path | Read tool retrieves the permitted document |
| 2 | SUMMARIZE | Question, path, text | Model receives question and retrieved text |
| 3 | SUCCESS | Question, path, text, summary | No additional call |

```mermaid
flowchart LR
    A[LLM: propose read] --> G{Allowed document?}
    G -->|Yes| B[Read tool]
    G -->|No| F[Failure]
    X[(Document store)] --> B
    B -->|Retrieved text| C[Update context]
    B -->|Read fails| F
    C --> D[LLM: summarize]
    D -->|Nonempty text| E[Success]
    D -->|Invalid output| F
```

**Why this is better:** The worker makes retrieval explicit, checks the proposed operation against trusted task scope, and provides only the selected document to the summarization call. A failed read cannot reach the summarization state through the illustrated transitions. The success condition here only establishes that retrieval occurred and a nonempty summary was returned; it does not establish factual accuracy. A real implementation also needs independent resource authorization and appropriate treatment of untrusted document content.

#### Example 2: Answering a question that requires multiple tool calls

Suppose an agent must determine whether there is sufficient stock to fulfill an order. It cannot know which inventory record to retrieve until it reads the order. This is a context-dependent decision rather than a fixed set of independent tool calls.

**Bad example — observations disappear into the conversation**

```python
messages = [question]
while True:
    proposal = ask_model(messages)
    if proposal == "DONE":
        break
    messages.append(str(call_tool(proposal)))
```

This simplified loop lacks a separate representation of the evidence needed to answer the question, explicit task-specific authorization and a bounded completion condition. Conversation history can be useful, but accumulating messages alone does not establish those properties.

**Formalized example — observations drive subsequent decisions**

```python
orders = {42: {"sku": "A12", "quantity": 5}}
inventory = {"A12": 8}


def read_order(order_id):
    return orders[order_id].copy()


def read_stock(sku):
    return inventory[sku]


def model(view):
    # Stand-in for an LLM selecting a tool based on its current context.
    if "order" not in view:
        return ("read_order", view["order_id"])
    return ("read_stock", view["order"]["sku"])


def fulfillment_worker(order_id, model, read_order, read_stock):
    # order_id is assumed to have been authorized upstream.
    c = {"order_id": order_id, "remaining_calls": 2}
    state = "DECIDE"

    while state not in {"SUCCESS", "FAILURE"}:
        if state == "DECIDE":
            if "order" in c and "stock" in c:
                state = "EVALUATE"
                continue
            if c["remaining_calls"] == 0:
                state = "FAILURE"
                continue

            view = {"order_id": c["order_id"]}
            if "order" in c:
                view["order"] = c["order"].copy()
            proposal = model(view)

            # Scope and order of operations are checked outside the LLM.
            if "order" not in c:
                expected = ("read_order", order_id)
            else:
                expected = ("read_stock", c["order"]["sku"])
            if proposal != expected:
                state = "FAILURE"
                continue
            c["proposal"] = expected
            state = "CALL_TOOL"

        elif state == "CALL_TOOL":
            name, argument = c["proposal"]
            c["remaining_calls"] -= 1
            try:
                if name == "read_order":
                    c["order"] = read_order(argument)
                else:
                    c["stock"] = read_stock(argument)
            except (KeyError, OSError):
                state = "FAILURE"
                continue
            state = "DECIDE"

        elif state == "EVALUATE":
            c["can_fulfill"] = c["stock"] >= c["order"]["quantity"]
            state = "SUCCESS"

    return state, c


status, context = fulfillment_worker(42, model, read_order, read_stock)
assert status == "SUCCESS"
assert context["can_fulfill"] is True
assert context["remaining_calls"] == 0
```

The example assumes trusted, schema-valid tool results and completed model/tool calls. The model is not permitted to choose arbitrary order IDs or inventory targets. The order's SKU determines which stock record is relevant, but production access controls must still authorize that resource independently.

```mermaid
flowchart LR
    A[LLM: select next read] --> G{Valid proposal?}
    G -->|No| F[Failure]
    G -->|Yes| B[Read order or stock]
    B -->|Observation| C[Update worker context]
    B -->|Error| F
    C --> D{Both observations present?}
    D -->|No| A
    D -->|Yes| E[Evaluate stock vs quantity]
    E --> S[Success]
```

In the concrete run, the first model call selects order 42. The read returns SKU A12 and quantity 5. The next model call receives that observation and proposes reading stock for A12. The worker obtains 8 and evaluates 8 ≥ 5. `SUCCESS` denotes completion of the evaluation, not necessarily sufficient stock; `can_fulfill` is the separate business result.

**Why this is better:** The same DECIDE control state is visited with different extended context. The tool call depends on actual observations, the final comparison is deterministic, and the number of external calls is bounded. With these simple fixed decisions, an ordinary deterministic program would be sufficient; an LLM is useful when a broader task genuinely requires flexible interpretation or selection among alternatives. The stock result is an observation, not a reservation or a guarantee of future availability.

These examples illustrate a central point: the model's context, the worker's state and external information must be reasoned about separately. The LLM does not need to own the agent's entire state to participate in its computation.

### 4. Combining DAGs and EFSMs

We distinguish between two levels of computation:

- **Inter-agent:** dependencies between agents (DAG).
- **Intra-agent:** transitions within a worker (EFSM).

```mermaid
flowchart TB
    subgraph O["Orchestrator - DAG"]
        direction LR
        A[Worker A] --> B[Worker B]
        B --> C[Worker C]
    end
    subgraph W["Inside Worker B - EFSM"]
        direction LR
        X[Act] --> Y[Observe]
        Y --> Z{Evaluate}
        Z -->|Continue| X
        Z -->|Complete| R[Return result]
    end
    B -.- X
```

The dotted line denotes an expanded view of Worker B, not an execution dependency.

A worker can contain cyclic behavior without introducing a cycle into its enclosing orchestration graph. Acyclicity does not, by itself, establish worker termination or correctness.

#### Example: Keeping local iteration out of orchestration

**Bad example — mixing retries with dependencies**

```python
edges = [
    ("prepare", "repair"),
    ("repair", "test"),
    ("test", "repair"),  # Retry encoded in the outer graph.
    ("test", "publish"),
]
```

The repair and test vertices form a cycle. This can be a legitimate control-flow graph, but it is not a DAG and cannot be scheduled as one using a topological ordering. The edges alone also do not distinguish passing from failing tests.

**Formalized example — DAG of computations, EFSM inside a vertex**

```python
dependencies = {
    "prepare": set(),
    "repair_worker": {"prepare"},
    "publish": {"repair_worker"},
}

# Illustrative execution of this three-vertex DAG.
code = prepare()
status, repaired, attempts = repair_worker(code)
if status == "SUCCESS":
    publish(repaired)
else:
    report_failure()
```

The `repair_worker` is the EFSM from Section 2. Its iterations are internal to that computation. The outer graph expresses dependencies; the status check expresses whether publication may proceed.

**Why this is better:** Local retries do not change the outer dependency graph. We can reason about the graph's acyclicity independently of the worker's behavior and distinguish completion from successful completion. A DAG edge alone is not a success condition. The example assumes a controlled publication operation and unchanged code between testing and publication; real systems must enforce these assumptions.

### 5. Tools

A tool represents an operation a worker can invoke. Its outcome can be used in a state transition, and the operation may also have an effect on an external environment.

A simplified input/output representation is:

```text
T : X → O
```

X is the input domain and O is the outcome domain. For an operation whose outcome depends on, or changes, the environment, an illustrative deterministic representation is:

```text
T : X × Ω → O × Ω
```

Ω denotes the domain of external environment states. Given input x and environment state ω, the operation returns an outcome o and resulting environment state ω′.

```mermaid
flowchart LR
    X[Input] --> T[Tool]
    W[Environment before] --> T
    T --> O[Outcome]
    T --> V[Environment after]
```

For example, reading a document produces an observation, while writing a document can modify the filesystem. In a simplified read-only example, the document contents remain unchanged.

The tool's outcome is distinct from the worker's decision about which control state to enter next.

#### Example: Separating a tool's outcome from control flow

**Bad example — a tool silently changes worker state**

```python
def read_document(path, context):
    try:
        context["text"] = read_text(path)
        context["state"] = "SUMMARIZE"
    except OSError:
        context["state"] = "DONE"
```

This function combines an external operation, context mutation and a control-flow decision. A read failure is also treated as completion.

**Formalized example — explicit input and outcome**

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class ReadOutcome:
    ok: bool
    text: str | None = None


def read_document(path: str) -> ReadOutcome:
    try:
        return ReadOutcome(True, read_text(path))
    except OSError:
        return ReadOutcome(False)


# Worker-side decision, not part of the tool.
outcome = read_document(path)
if outcome.ok:
    context["text"] = outcome.text
    state = "SUMMARIZE"
else:
    state = "FAILURE"
```

**Why this is better:** The tool has an explicit outcome that can be tested independently of the worker. Failure is distinguishable from a successful read, even when the document is empty. Control-flow decisions remain visible in the worker. The example does not grant file permissions or establish that a path is authorized; those are separate concerns.

### 6. Hooks

We model a hook as an event-triggered conditional intervention. In particular, information from a preceding state or operation can determine whether the intervention takes place.

A guard g can be represented as a Boolean-valued function:

```text
g : S × C × O → {0, 1}
```

Here s is a control state, c is the context and o is an observation. For the relevant event, the intervention is eligible when g(s, c, o) = 1.

For example, a hook may record a diagnostic when a test fails:

```mermaid
flowchart LR
    A[Test result] --> G{Tests failed?}
    G -->|Yes| H[Record diagnostic]
    G -->|No| B[Continue execution]
    H --> B
```

A hook can also be associated with an event before an operation takes place. It need not change the control state; in the example above, it records information before execution continues.

#### Example: Making the hook condition explicit

**Bad example — an unconditional side effect**

```python
def after_test(result):
    record_diagnostic("Tests failed")
```

If the callback runs after every test, it records a failure even when the test passes.

**Formalized example — event and guard**

```python
def should_record(event, state, result):
    return (
        event == "TEST_COMPLETED"
        and state == "TEST"
        and result.passed is False
    )


def diagnostic_hook(event, state, result):
    if should_record(event, state, result):
        record_diagnostic("Tests failed")
```

The predicate represents the guard in the mathematical definition. The diagnostic is the intervention. Neither needs to choose the worker's next control state.

**Why this is better:** The intervention has a precise triggering condition that can be tested with passing results, failing results and unrelated events. Merely naming a callback `after_test` does not establish when it should act. This example illustrates conditional behavior; a security-critical hook would additionally require assurance that all relevant operations actually pass through its enforcement point.

### 7. Skills

A skill is a reusable unit of behavior. In our model, an executable skill can be represented as a sub-EFSM that logically groups related states and transitions.

At a high level, we can describe a skill K using its own control states, context domain, events and transitions:

```text
K = (Sₖ, Cₖ, Σₖ, Δₖ, sₖ₀, Fₖ)
```

The skill can be treated as a logical unit when reasoning about the behavior of its enclosing worker.

```mermaid
flowchart LR
    subgraph K["Document extraction skill"]
        direction TB
        B[Read document] --> C[Extract text]
        C --> D{Validate extraction}
        D -->|Valid| E[Success]
        D -->|Invalid| F[Failure]
    end
    A[Worker state] --> B
    E --> G[Continue worker]
    F --> H[Handle failure]
```

A Markdown file can describe a procedure. This is distinct from an executable skill whose behavior is represented by states and transitions.

#### Example: Distinguishing instructions from executable behavior

**Bad example — a skill expressed only as instructions**

```python
skill = "Read the document, extract its text, validate it, and return it."
result = ask_model(skill, document_path)
```

This is useful guidance for a model, but the code does not establish that reading, extraction or validation actually occurred. The returned text alone is not evidence that the procedure was followed.

**Formalized example — an executable unit of behavior**

```python
def extraction_skill(path):
    # READ -> EXTRACT -> VALIDATE -> SUCCESS or FAILURE
    try:
        document = read_document_bytes(path)
        text = extract_text(document)
    except (OSError, ValueError):
        return "FAILURE", None

    if not valid_extraction(text):
        return "FAILURE", None
    return "SUCCESS", text


status, text = extraction_skill(document_path)
state = "SUMMARIZE" if status == "SUCCESS" else "FAILURE"
```

The function illustrates a small sub-EFSM with an entry, identifiable computational stages and two terminal outcomes. The control states are implicit in the straight-line code and branches; this is not an EFSM execution engine.

**Why this is better:** The enclosing worker can invoke the skill as a single logical unit without losing the distinction between success and failure. The success path necessarily invokes the validation function, assuming the operations return normally. The strength of the guarantee depends on what `valid_extraction` actually checks. Instruction-based skills remain useful for guidance; they simply do not provide the same execution property on their own.

### 8. MCP Servers

A Model Context Protocol (MCP) server is an external capability provider. Depending on the server, these capabilities may include tools, resources and prompts.

We can represent the capabilities exposed by a server M as a set:

```text
Cap(M) = Tₘ ∪ Rₘ ∪ Pₘ
```

The sets denote the exposed tools, resources and prompts, respectively, with each capability identified by its type and identity. Any of these sets may be empty.

```mermaid
flowchart LR
    A[Worker] <--> B[MCP client]
    B <--> C[MCP server]
    C --- T[Tools]
    C --- R[Resources]
    C --- P[Prompts]
```

For example, a database MCP server might expose a query tool. The presence of that capability does not define the behavior of the worker or authorize every possible query.

#### Example: Distinguishing discovery from permission

Consider a hypothetical database MCP server exposing two tools: `read_record` and `delete_record`. The current task only requires reading a particular record.

**Bad example — treating discovered capabilities as authorized**

```python
# Illustrative client interface, not an MCP SDK example.
tools = client.list_tools()
request = ask_model(question, tools)
result = client.call_tool(request.name, request.arguments)
```

This forwards a model-proposed call without checking whether the selected operation or target record is appropriate for the task. The server may independently reject the call, but the client has not established that restriction.

**Formalized example — explicit capability and task scope**

```python
# Fixed client identity and a trusted, task-specific record identifier.
allowed_record = "record-42"


def permitted_call(name, arguments):
    return (
        name == "read_record"
        and arguments == {"record_id": allowed_record}
    )


request = ask_model(question, ["read_record"])
if permitted_call(request.name, request.arguments):
    result = client.call_tool(request.name, request.arguments)
else:
    result = "DENIED"
```

**Why this is better:** Discovery, exposure to the model and permission to invoke a capability are distinct concepts. The illustrative client refuses deletion and reads of other records, even if the server advertises those capabilities. In a real deployment, the authenticated server must enforce the relevant resource permissions independently; this local example is not a complete MCP security architecture.

### 9. Decision-Making and Authorization

An LLM can propose actions within a worker. The ability to propose an action is distinct from the authority to execute it.

Let A be the available action space, and let A_allowed(q, c) be the subset authorized by trusted policy for task q and execution context c:

```text
A_allowed(q, c) ⊆ A
```

A proposed action a must satisfy the following necessary condition before execution:

```text
a ∈ A_allowed(q, c)
```

Actions include their relevant arguments and target resources, rather than just the names of operations.

```mermaid
flowchart LR
    A[Proposed action] --> B{Authorized?}
    B -->|Yes| C[May proceed]
    B -->|No| D[Reject action]
    P[Trusted policy] --> B
```

Authorization is not a guarantee of correctness. Similarly, reaching a terminal state does not necessarily mean that a worker has satisfied its objective.

**The model proposes. The system authorizes.**

#### Example: A legitimate prompt does not authorize every action

Suppose a user requests a summary of `report.txt` but has not authorized sending it anywhere.

**Bad example — input approval substitutes for action approval**

```python
if input_is_acceptable(question):
    action = propose_action(question)
    execute(action)
```

The input check says nothing about whether the particular proposed action is permitted. For example, a model might propose sending the document rather than summarizing it locally.

**Formalized example — authorization at the point of action**

```python
# Simplified trusted policy for this task; not supplied by the model.
allowed = {("read", "report.txt")}


def authorize(action):
    return action in allowed


# Here an action is a tuple (operation, target).
assert authorize(("read", "report.txt"))
assert not authorize(("read", "private.txt"))
assert not authorize(("send", "report.txt"))

action = propose_action(question)
if authorize(action):
    execute(action)
else:
    reject(action)
```

**Why this is better:** In this simplified action space, the decision to execute is independent of the model's decision to propose an action. Both an unauthorized target and an unauthorized operation are rejected. In practice, the enforcement point must check the authenticated identity, canonical resource identifiers, relevant arguments and current policy, and prevent alternate execution paths from bypassing it. An authorized action can still be incorrect; authorization is a necessary condition, not proof of task success.

---

DAGs and EFSMs are established mathematical abstractions. Our model is concerned with how we apply them to the composition and behavior of agentic systems.

The mathematical exposition was prepared with AI assistance.

[Konvextra](https://www.konvextra.com) · Intelligence without limitations.
