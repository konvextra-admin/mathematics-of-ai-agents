# The Mathematics of the AI Agent Harness

**Konvextra | Public Mathematical Foundations**

This document extends the [Konvextra agent model](./KONVEXTRA_AGENTS.md). It develops a framework-independent abstraction of an agent harness, the relationship between a harness and an agent, and the conditions under which a harness can constrain, verify and evolve agent behavior.

The definitions are conceptual. They describe public mathematical foundations, not the implementation of Konvextra's runtime or coding harnesses.

## 1. What is a harness?

An agent is a computation. A harness provides the mechanisms through which that computation interacts with models, tools, context and its environment, and the constraints under which those mechanisms may be used.

A harness is not simply a collection of prompts, tools or skills. A collection defines available capabilities, but it does not specify when they may be invoked, how observations affect execution or what constitutes a valid result.

We distinguish three abstractions:

| Abstraction | Mathematical representation | Responsibility |
| --- | --- | --- |
| Orchestrator | Directed acyclic graph (DAG) | Dependencies between agent invocations |
| Worker | Extended finite-state machine (EFSM) | Control flow and context-dependent behavior |
| Harness | Structured tuple of capabilities, policies and execution mechanisms | How worker operations are mediated, constrained and evaluated |

A worker can be expressed without committing to a particular harness implementation. Conversely, a compatible harness can support multiple workers.

## 2. Formal definition

We represent a harness as the ordered tuple

$$
\mathcal{H}=(\mathcal{K},\mathcal{J},\mathcal{T},\mathcal{M},\mathcal{P},\mathcal{A},\mathcal{V},\mathcal{R}).
$$

| Component | Meaning |
| --- | --- |
| $\mathcal{K}$ | Registry of executable skills and their interfaces |
| $\mathcal{J}$ | Registry of event-triggered, guarded hooks |
| $\mathcal{T}$ | Registry of typed tools and their interfaces |
| $\mathcal{M}$ | External capability providers, including MCP servers |
| $\mathcal{P}$ | Context selection, update and persistence policies |
| $\mathcal{A}$ | Authorization and admissibility policies |
| $\mathcal{V}$ | Verification predicates and acceptance criteria |
| $\mathcal{R}$ | Runtime semantics: dispatch, event routing, budgets, timeouts and termination |

These components need not be disjoint. For instance, a tool may be exposed by an MCP server, invoked within a skill and subject to a hook. Its availability, invocation and authorization are nevertheless different properties.

The tuple is a specification of a harness, not a guarantee that its implementation enforces the specification. The execution semantics are essential.

## 3. A harnessed worker

Following the [worker abstraction](./KONVEXTRA_AGENTS.md), let

$$
W=(S,C,\Sigma,\Delta,s_0,F),
$$

where $S$ is the finite set of control states, $C$ is the extended context domain, $\Sigma$ is the event domain, $\Delta$ is the transition rule, $s_0$ is the initial state and $F\subseteq S$ is the set of terminal states.

At step $t$, the worker configuration is

$$
z_t=(s_t,c_t)\in S\times C.
$$

A harnessed worker is the pair

$$
\widehat{W}=(W,\mathcal{H}).
$$

The worker supplies its control structure. The harness supplies the mechanisms and constraints governing its operations. For the pair to be well-defined, the referenced capabilities, input and output types, events, and required policies must be compatible.

Let $\Omega$ denote the external environment state domain and $B$ the runtime bookkeeping domain (including remaining budgets and outstanding operations). The extended execution configuration is

$$
\xi_t=(z_t,\omega_t,b_t)\in(S\times C)\times\Omega\times B.
$$

The harness-induced transition relation is written

$$
\xi_t\xrightarrow{\;\mathcal{H},\ell_t\;}\xi_{t+1},
$$

where $\ell_t$ is an execution label recording the relevant event, action, observation or rejection. The relation may be nondeterministic because model outputs, external services and concurrent execution need not be deterministic.

The worker's transition rule remains responsible for its application-level state progression. The harness mediates operation execution and supplies admissible events to that rule. This avoids identifying the harness with the worker itself.

## 4. The components of a harness

### 4.1 Skills

An executable skill is a reusable unit of computation with an identifiable entry, exit and interface. A skill $K_i\in\mathcal{K}$ can be represented as a sub-EFSM:

$$
K_i=(S_i,C_i,\Sigma_i,\Delta_i,s_{i,0},F_i).
$$

Let $I_i$ and $O_i$ denote its input and output domains. A binding function maps the enclosing worker's configuration into the skill's input domain; a return mapping incorporates the skill's outcome into the enclosing worker's context and transition logic.

$$
\begin{aligned}
\operatorname{bind}_i &: S\times C\rightharpoonup I_i,\\
\operatorname{return}_i &: C\times O_i\rightharpoonup C.
\end{aligned}
$$

The symbol $\rightharpoonup$ denotes a partial function. A skill may be unavailable for a particular input or state.

A Markdown instruction can guide a model, but it does not establish that the prescribed steps were executed. An executable skill has explicit computational behavior. Its internal tool calls and nested skills remain subject to the harness's policies.

### 4.2 Hooks

A hook is a conditional intervention associated with an execution event. Let $O$ denote the observation domain. A hook can be represented as

$$
J_i=(e_i,g_i,f_i),
$$

where $e_i\in\Sigma$ is the triggering event type,

$$
g_i:S\times C\times O\rightarrow\{0,1\}
$$

is a guard, and $f_i$ produces an intervention, such as a context update, a rejection, a verification request or a proposed operation.

For an observation $o$ associated with event $e$, the hook is eligible precisely when

$$
e=e_i\;\land\;g_i(s,c,o)=1.
$$

Examples include validating a tool result, requesting human approval before a write, and preventing a worker from entering its success state until a test has passed.

Eligibility does not define conflict resolution. When multiple hooks are eligible, $\mathcal{R}$ must specify ordering, precedence or permitted concurrent execution. Hooks cannot bypass authorization by introducing operations through an alternate path.

### 4.3 Tools

A tool is a typed operation. For a tool $T_i\in\mathcal{T}$ with input domain $X_i$ and outcome domain $O_i$, a simplified environment-dependent representation is

$$
T_i:X_i\times\Omega\rightharpoonup O_i\times\Omega.
$$

Equivalently, a nondeterministic operation can be represented by a relation

$$
T_i\subseteq(X_i\times\Omega)\times(O_i\times\Omega).
$$

A tool may read data, modify a file, execute a computation or perform another external operation. Failures, timeouts and uncertain external effects must be represented as outcomes or runtime events rather than silently interpreted as success.

An operation is not authorized merely because its tool is present in $\mathcal{T}$.

### 4.4 MCP servers

An MCP server is a capability provider rather than an agent or an authorization policy. For server $M_i\in\mathcal{M}$, let

$$
\operatorname{Cap}(M_i)=T_{M_i}\cup R_{M_i}\cup P_{M_i}
$$

represent its exposed tools, resources and prompts, identified by type and provider identity.

The set of discovered capabilities at a particular execution configuration may vary over time. Let $\mathcal{U}$ be the domain of capability descriptors and

$$
D:\mathcal{M}\times\Omega\rightarrow 2^{\mathcal{U}}
$$

be a discovery abstraction. Discovery makes a capability known; registration makes it eligible for consideration; authorization determines whether a particular invocation is permitted. These are separate operations.

### 4.5 Context management

The worker context $c_t$ is not necessarily identical to the input supplied to an LLM. Let $\mathcal{L}$ denote the model-input domain. A context selection function

$$
P:S\times C\rightarrow\mathcal{L}
$$

produces the model's current view:

$$
m_t=P(s_t,c_t).
$$

Context management also defines how trusted state and observations are persisted, retrieved and incorporated. One possible update abstraction is

$$
U:C\times\Sigma\times O\rightharpoonup C.
$$

The harness controls the use of such updates; the worker defines how their results affect its transitions. Context compaction or summarization must not silently remove authoritative constraints, resource identities or evidence required for acceptance. External observations and model-generated text are not automatically trusted policy.

### 4.6 Authorization

Let $A$ be the action domain. An action includes its operation, arguments and target resource, not only its tool name. For task $q$, authenticated principal $u$ and configuration $\xi$, define

$$
\mathcal{A}_{\mathrm{allowed}}(q,u,\xi)\subseteq A.
$$

A candidate action $a$ is admissible only if it is permitted by the worker's current control state, available through a compatible capability, and authorized under trusted policy. Including any required approval and budget checks, write

$$
A_{\mathrm{exec}}(q,u,\xi)=A_W(\xi)\cap A_{\mathrm{cap}}(\xi)\cap\mathcal{A}_{\mathrm{allowed}}(q,u,\xi)\cap A_{\mathrm{budget}}(\xi).
$$

This intersection defines the actions that may proceed, not the actions that are guaranteed to succeed. Approval requests must be bound to the actual action being approved, and authorization must remain valid when the operation is dispatched.

### 4.7 Verification

Verification determines whether specified properties of an observation, artifact or execution trace hold. Let $\mathcal{E}$ be an evidence domain. A task-specific predicate can be written as

$$
v_j:Q\times C\times\mathcal{E}\rightarrow\{0,1\},
$$

where $Q$ denotes the task domain. Given trusted evidence $\eta$, an illustrative acceptance condition is

$$
V_{\mathrm{accept}}(q,c,\eta)=\bigwedge_{j\in I_q}v_j(q,c,\eta).
$$

Here $I_q$ identifies the verification requirements for the task. A test result, schema check, proof checker or human approval may contribute evidence, depending on the required property. Verification establishes only the properties actually checked. A passing test suite does not prove the absence of all defects.

### 4.8 Runtime semantics

The runtime component $\mathcal{R}$ specifies the operational rules needed to interpret the preceding components. These include event dispatch, capability binding, hook ordering, nested skill execution, budgets, deadlines, cancellation, error propagation and audit records.

A runtime must distinguish a rejected proposal, a failed operation, an operation with uncertain external effects and a successful operation. A retry is not necessarily safe for a non-idempotent operation. Verification and authorization must apply to nested invocations as well as top-level actions.

## 5. Model proposals and execution authority

A language model can be represented as a conditional distribution over proposals:

$$
a_t\sim\pi_\theta(\cdot\mid m_t),\qquad m_t=P(s_t,c_t).
$$

A proposal may be malformed, unavailable, unauthorized or inconsistent with the worker's current state. It is not an execution command merely because the model generated it.

For a valid proposal, the necessary execution condition is

$$
a_t\in A_{\mathrm{exec}}(q,u,\xi_t).
$$

If execution proceeds, the operation produces an outcome and potentially an updated environment. The runtime routes the resulting event to the worker after applicable checks. For an admissible event $e_t$, the worker transition may be expressed as

$$
(s_{t+1},c_{t+1})=\Delta(s_t,c_t,e_t).
$$

A rejected proposal instead produces a rejection event. The worker may repair, request approval or terminate, subject to its transition rules and runtime constraints.

```mermaid
flowchart TD
    W[Worker state and context] --> P[Select model context]
    P --> L[LLM proposes an action]
    L --> A{Action admissible?}
    A -->|No| R[Rejection event]
    A -->|Yes| T[Dispatch authorized operation]
    T --> O[Outcome or failure]
    O --> H[Applicable hooks and verification]
    H --> E[Admissible outcome event]
    R --> D[Worker transition]
    E --> D
    D --> N{Terminal state?}
    N -->|No| W
    N -->|Yes| F[Return terminal outcome]
```

This diagram depicts a simplified model-mediated operation. Deterministic worker transitions need not invoke an LLM. Pre-dispatch checks are included in the admissibility decision; applicable post-operation hooks and checks are shown separately.

> **The model proposes. The system authorizes. The worker transitions.**

## 6. What can be guaranteed?

A useful mathematical abstraction should distinguish properties that follow from the specification from properties that require additional assumptions.

### Authorization safety

Let $\rho=(\xi_0,\ell_0,\xi_1,\ldots)$ be an execution trace. If every external dispatch is mediated by a trusted enforcement point, and its policy and capability bindings are sound, then

$$
\forall t:\quad
\ell_t=\operatorname{dispatch}(a_t)\;\Longrightarrow\;
a_t\in A_{\mathrm{exec}}(q,u,\xi_t).
$$

This follows because dispatch is permitted only after the membership check. It does not establish that the trusted policy is complete or correctly configured, that a tool behaves according to its declared effects, or that the model produces a correct answer.

### Verified completion

Partition terminal states into success and non-success outcomes, including failure or cancellation. A success transition can be guarded by

$$
s_{t+1}\in F_{\mathrm{success}}\;\Longrightarrow\;V_{\mathrm{accept}}(q,c_{t+1},\eta_{t+1})=1.
$$

This property requires enforcement on every success path and evidence tied to the actual accepted artifact or state. If an artifact changes after validation, earlier evidence may no longer be sufficient.

### Bounded execution

A finite set of control states does not imply a finite execution trace. An EFSM can revisit states indefinitely.

A sufficient abstract condition for bounded iteration is a ranking function $r:B\rightarrow\mathbb{N}_0$ that strictly decreases on every permitted nonterminal transition (or on each completed iteration, with bounded steps between decreases). Exhaustion must force a terminal outcome. Individual blocking operations must also have enforced bounds if wall-clock termination is required.

Bounded execution guarantees termination under the stated assumptions, not successful completion.

## 7. Example: a coding worker

Consider a worker responsible for implementing and testing a software change. It can be modeled with the control states PLAN, MODIFY, TEST, EVALUATE, SUCCESS and FAILURE.

```mermaid
flowchart LR
    P[Plan] --> M[Modify]
    M --> T[Run tests]
    T --> E{Evaluate evidence}
    E -->|Valid acceptance evidence| S[Success]
    E -->|Repair permitted| M
    E -->|Cannot repair within budget| F[Failure]
```

A compatible harness could bind the following components:

| Harness component | Example binding |
| --- | --- |
| Skills | Implement change, execute test procedure |
| Hooks | Invalidate previous test evidence after modification |
| Tools | Read files, edit files, run approved tests |
| MCP providers | Repository metadata or issue-tracker resources |
| Context policy | Preserve task scope, current revision and test evidence |
| Authorization | Restrict modifications to the authorized worktree and permitted operations |
| Verification | Require passing tests for the current revision and any other acceptance criteria |
| Runtime | Enforce finite repair attempts, deadlines and explicit failure outcomes |

Suppose $d$ identifies the current artifact revision, and the harness records test evidence $(d_{\mathrm{tested}},p)$, where $p\in\{0,1\}$ represents the test outcome. A necessary success condition is

$$
v(d,d_{\mathrm{tested}},p)=(d=d_{\mathrm{tested}})\land(p=1).
$$

A simplified guard illustrates the distinction between the model reporting completion and the system accepting completion:

```python
def can_accept(current_revision, test_evidence):
    return (
        test_evidence is not None
        and test_evidence["revision"] == current_revision
        and test_evidence["passed"] is True
    )
```

The example assumes revision identity covers all inputs relevant to the test and that evidence is obtained through trusted mechanisms. It is not a complete acceptance policy or runtime implementation.

## 8. Harness composition

An orchestrator can be represented by $G=(V,E)$, where each vertex denotes an agent invocation. Let

$$
\lambda:V\rightarrow\{(W,\mathcal{H})\mid W\text{ and }\mathcal{H}\text{ are compatible}\}
$$

assign a harnessed worker to each vertex in a worker-only orchestration example. Nested orchestrators can be represented by hierarchical composition.

```mermaid
flowchart LR
    A[Prepare task] --> B[Worker A + harness]
    A --> C[Worker B + harness]
    B --> D[Validate and combine results]
    C --> D
```

Workers may use shared or distinct harnesses. Each invocation must maintain its own execution context, authorization scope and budget accounting. Shared external resources require appropriate coordination; DAG independence does not necessarily imply absence of resource conflicts.

Local repair loops remain within workers. They do not introduce cycles into the outer dependency graph. A downstream vertex may require verified successful outputs, not merely terminated predecessors.

## 9. Governed harness evolution

The tuple representation provides a vocabulary for discussing harness evolution. We distinguish a proposed change to a harness from an accepted change to its operational specification.

Let $\mathfrak{H}$ denote a domain of harness specifications and $\mathfrak{D}$ a domain of execution evidence, evaluations and failure observations. A candidate-generation function may be written as

$$
\widetilde{\mathcal{H}}_{n+1}=\Phi(\mathcal{H}_n,D_n),\qquad D_n\in\mathfrak{D}.
$$

The index $n$ denotes a harness revision, not a worker execution step. The candidate generator may use models, deterministic rules or human input. Candidate generation alone confers no authority to deploy the candidate.

Let $I_1,\ldots,I_k$ be trusted invariants over candidate specifications, and let $J$ be an evaluation objective. For example, $J$ could measure a defined trade-off between task success, cost and execution time. A conservative illustrative acceptance rule is

$$
\operatorname{Accept}(\widetilde{\mathcal{H}},\mathcal{H})=
\operatorname{Compatible}(\widetilde{\mathcal{H}})\land
\left(\bigwedge_{i=1}^{k} I_i(\widetilde{\mathcal{H}})\right)\land
\operatorname{Approved}(\widetilde{\mathcal{H}})\land
\operatorname{EvalPass}(\widetilde{\mathcal{H}},\mathcal{H}).
$$

In a deterministic evaluation, an example of the last condition is $J(\widetilde{\mathcal{H}})\ge J(\mathcal{H})$. In stochastic evaluation, a more defensible criterion may require a prespecified lower confidence bound on the difference to exceed a chosen threshold, using independent evaluation data and appropriate statistical assumptions.

The accepted revision is then

$$
\mathcal{H}_{n+1}=
\begin{cases}
\widetilde{\mathcal{H}}_{n+1}, & \operatorname{Accept}(\widetilde{\mathcal{H}}_{n+1},\mathcal{H}_n)=1,\\
\mathcal{H}_n, & \text{otherwise}.
\end{cases}
$$

```mermaid
flowchart LR
    H[Current harness] --> D[Execution evidence]
    D --> P[Propose candidate revision]
    P --> V{Independent acceptance gate}
    V -->|Pass| N[Accept new revision]
    V -->|Fail| K[Retain current revision]
```

The acceptance gate and its controlling invariants must remain outside the candidate's authority to modify. A candidate cannot grant itself broader permissions, weaken its own mandatory evaluation or redefine success to pass the gate. Changes to trusted policy require separately authorized governance. Revision identities, evaluation evidence and rollback procedures are important for operational accountability.

This is a conceptual model of governed evolution, not a claim that arbitrary harnesses can autonomously improve, that evaluation scores generalize to unseen tasks, or that any particular implementation of self-evolving harnesses follows these equations.

## 10. Conclusion

A worker describes a computation's control flow. An orchestrator describes its dependencies with other computations. A harness describes the mechanisms and constraints through which that computation executes.

The tuple

$$
\boxed{\mathcal{H}=(\mathcal{K},\mathcal{J},\mathcal{T},\mathcal{M},\mathcal{P},\mathcal{A},\mathcal{V},\mathcal{R})}
$$

makes these responsibilities explicit and gives us a common vocabulary for discussing agent execution, composition, authorization, verification and evolution independently of any particular model provider or agent framework.

The objective is not to eliminate probabilistic reasoning from agent systems. It is to distinguish probabilistic proposals from enforceable execution properties and to identify precisely what must be engineered, tested and verified.

---

Related documents: [Konvextra Agents](./KONVEXTRA_AGENTS.md) | [The Problem with Agents](./PROBLEM_WITH_AGENTS.md)

[Konvextra](https://www.konvextra.com/) | Intelligence without limitations.
