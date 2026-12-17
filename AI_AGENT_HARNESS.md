
# A formal model of agent harnesses

**Konvextra · Mathematical foundations of AI agents**

A model proposes a benchmark result. The record exists, the JSON is valid, and the reported latency meets the target. Should the agent publish it as a measured result?

If the record came from a fitted curve, the answer is **no**. The model has produced a well-formed proposal, the user may have permission to read the record, and the evidence still fails the task. These are three different decisions.

> The model proposes. The system authorizes. Evidence determines whether the task succeeded.

This chapter develops the [worker and orchestrator model](./KONVEXTRA_AGENTS.md) and the [harness specification](./AI_AGENT_HARNESS.md) through one executable example. It describes a public abstraction. All benchmark records below are synthetic.

[Formal model](#1-the-three-objects) · [Execution](#2-one-execution-step) · [Composition](#3-composition-and-joint-success) · [Python example](#4-an-executable-worker) · [LLM adapters](#5-two-llm-adapters) · [Failure cases](#6-where-harnesses-fail) · [Evolution](#7-improving-a-harness)

## 1. The three objects

| Object | Representation | Question it answers |
| --- | --- | --- |
| Orchestrator | Directed acyclic graph $G=(V,E)$ | Which invocations depend on which results? |
| Worker | Extended finite-state machine $W$ | Which transitions can this computation take? |
| Harness | Specification $\mathcal H$ | How are capabilities exposed, actions mediated, and outcomes checked? |

A vertex denotes an invocation. An edge carries a dependency, such as a validated artifact required by another invocation. A worker can loop while the invocation graph stays acyclic. If one entire workflow must repeat, an outer controller can instantiate another DAG. A back edge in the original graph would change the graph model.

### Worker and configuration

$$
W=(S,C,\Sigma,\Delta,s_0,F),\qquad z_t=(s_t,c_t)\in S\times C
$$

$S$ is a finite set of control states, $C$ the mutable context domain, $\Sigma$ an event alphabet, $s_0$ the initial state, and $F$ the terminal states. For a deterministic worker with guards, use a partial transition function

$$
\Delta:S\times C\times\Sigma\rightharpoonup S\times C.
$$

An undefined transition requires an explicit runtime response, such as rejection. A finite set of control states permits unbounded traces and potentially unbounded context.

### Harness

$$
\mathcal H=(\mathcal K,\mathcal J,\mathcal T,\mathcal M,
\mathcal P,\mathcal A,\mathcal V,\mathcal R),\qquad
\widehat W=(W,\mathcal H).
$$

| Component | Meaning | Example |
| --- | --- | --- |
| $\mathcal K$ | Skills with input and return contracts | Compare runs under a fixed protocol |
| $\mathcal J$ | Guarded, event-triggered hooks | Reject stale evidence before publication |
| $\mathcal T$ | Typed tools | Read one benchmark record |
| $\mathcal M$ | External capability providers, including MCP servers | Discover a read-only benchmark service |
| $\mathcal P$ | Context selection, updates and persistence | Show only the current user's candidate IDs |
| $\mathcal A$ | Authorization and admissibility | Restrict reads by user, task and record |
| $\mathcal V$ | Verification predicates | Check provenance, latency and minimum cost |
| $\mathcal R$ | Runtime rules | Order hooks, dispatch tools, debit budgets and terminate |

The same worker can run under different compatible harnesses. Compatibility requires agreement on types, events, capability bindings and required policies. Listing a policy in the tuple does not establish that every execution path enforces it.

## 2. One execution step

Write $q$ for the task and $u$ for the authenticated principal. The extended configuration includes the external environment $\omega_t$ and runtime bookkeeping $b_t$, including budgets and outstanding operations.

$$
\xi_t=(z_t,\omega_t,b_t)\in(S\times C)\times\Omega\times B,
\qquad \xi_t\xrightarrow{\mathcal H,\ell_t}\xi_{t+1}.
$$

The label $\ell_t$ records a proposal, rejection, dispatch, observation or other event. Several transitions can occur during one model turn.

### Proposal and authorization

The harness selects model-visible context $m_t=P_{\mathcal H}(s_t,c_t)$. A language model samples a proposal $r_t\sim\pi_\theta(\cdot\mid m_t)$. Parsing either yields a typed action $a_t$ or emits a rejection. An action includes its operation, bound provider, arguments and target resource.

$$
\begin{aligned}
A_{\mathrm{exec}}(q,u,\xi_t)
={}&A_W(\xi_t)\cap A_{\mathrm{cap}}(\xi_t)\\
&\cap\mathcal A_{\mathrm{allowed}}(q,u,\xi_t)
\cap A_{\mathrm{budget}}(\xi_t).
\end{aligned}
$$

The four terms require a legal worker state, an available compatible capability, trusted authorization including any approvals, and sufficient resources. The essential safety property is

$$
\mathrm{dispatch}(a_t)\implies a_t\in A_{\mathrm{exec}}(q,u,\xi_t).
$$

Membership permits dispatch. The runtime may still defer it. Recheck the final bound arguments after edits or hooks. Apply this rule to nested skills, retries and MCP calls as well as direct tool calls.

```mermaid
flowchart TD
    P[Select context and request proposal] --> A{Valid and allowed?}
    A -->|No| R[Record rejection]
    A -->|Yes| D[Dispatch bound tool]
    D --> V{Evidence sufficient?}
    V -->|Yes| S[Verified success]
    V -->|No| R
    R --> B{Attempts remain?}
    B -->|Yes| P
    B -->|No| F[Budget exhausted]
```

### Skills, hooks and observations

A skill $K_i$ can itself be an EFSM. Its parent supplies an input and incorporates its output through partial functions

$$
\mathrm{bind}_i:S\times C\rightharpoonup I_i,\qquad
\mathrm{return}_i:C\times O_i\rightharpoonup C.
$$

A hook $J_j=(e_j,g_j,h_j)$ specifies the triggering event, guard and intervention. The runtime resolves conflicts between eligible hooks. A hook that changes a tool's target invalidates any approval tied to the original target.

For a successful deterministic tool call, $(o_t,\omega_{t+1})=T_i(x_t,\omega_t)$. The runtime routes the observation as an event $e_t$ and the worker applies $(s_{t+1},c_{t+1})=\Delta(s_t,c_t,e_t)$. An external write may succeed even when its reply times out. Represent an unknown outcome explicitly and reconcile it before retrying.

### Three separate guarantees

| Property | Required condition | Limit |
| --- | --- | --- |
| Authorized execution | All effectful paths pass a sound enforcement point | An authorized operation can still produce a wrong result |
| Verified completion | Every success transition requires $V_q(y,e)=1$ for artifact $y$ and evidence $e$ | Incomplete predicates can accept an incorrect result |
| Bounded execution | Every loop consumes a finite budget and blocking calls have enforceable bounds | Exhaustion is a valid failure outcome |

A sufficient termination argument uses a natural-valued rank that strictly decreases on each retry, finite work between retries, and bounded waits. A counter alone cannot interrupt a hung call.

## 3. Composition and joint success

Suppose one worker retrieves an approved price and another retrieves measured latency. Both pass local checks. The price refers to configuration A while the latency refers to B. Reporting them as one result invents a configuration.

For required invocations $D(q)$, use a join predicate over their outputs and a final goal predicate.

$$
V_{\mathrm{joint}}=
\left(\bigwedge_{i\in D(q)} V_i(y_i,e_i)\right)
\land V_{\mathrm{join}}(\mathbf y,\mathbf e)
\land V_q(Y,\mathbf e).
$$

Here $V_{\mathrm{join}}$ checks configuration identity and snapshot version. $V_q$ compares the joined result against all eligible alternatives under the specified protocol. A global verifier must establish coverage of the candidate set before claiming a minimum.

DAG independence allows concurrency. It says nothing about two workers consuming the same remaining budget or updating the same artifact. Reserve shared resources atomically and validate versions on commit.

## 4. An executable worker

**Task.** Select the cheapest authorized, measured run with time to first token (TTFT) at or below 3,000 ms. Break cost ties by run ID. The catalog is a trusted, fixed snapshot of comparable runs for one model, prompt and measurement protocol. Prices are whole US dollars.

| ID | Cost | TTFT | Evidence | Access | Decision |
| --- | ---: | ---: | --- | --- | --- |
| A | 900 | 2,500 ms | Projection | Allowed | Cannot establish measured performance |
| B | 1,200 | 3,000 ms | Measurement | Allowed | Correct result at the inclusive boundary |
| C | 1,600 | 2,200 ms | Measurement | Allowed | Faster, more expensive |
| D | 700 | 2,300 ms | Measurement | Restricted | Reject before dispatch |

A database query would solve this small task directly. Its purpose here is to give us an independent oracle for judging an LLM's decisions. In production, use the deterministic query when it suffices.

Save the following block as `harness.py`. It runs with Python 3.11+ and Pydantic 2. The offline tests need no model, API key or network access.

```bash
python -m pip install "pydantic>=2,<3"
python harness.py
```

```python
import json
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, ConfigDict, ValidationError


class Proposal(BaseModel):
    # A valid schema is only the first gate. "D" is syntactically valid.
    model_config = ConfigDict(extra="forbid", strict=True)
    operation: Literal["read_run"]
    run_id: str


@dataclass(frozen=True)
class Run:
    usd: int
    ms: int
    measured: bool


CATALOG = {
    "A": Run(900, 2500, False), "B": Run(1200, 3000, True),
    "C": Run(1600, 2200, True), "D": Run(700, 2300, True),
}
# In a service, resolve this from authenticated identity and task scope.
ACCESS = {"analyst": frozenset("ABC")}
LIMIT_MS = 3000


def verified(key, observed, allowed):
    # Trust the snapshot, never a price, latency or success flag from the LLM.
    eligible = [k for k in allowed if CATALOG[k].measured
                and CATALOG[k].ms <= LIMIT_MS]
    winner = min(eligible, key=lambda k: (CATALOG[k].usd, k), default=None)
    return key == winner and key in allowed and observed == CATALOG[key]


# Delta is partial. An unexpected event stops execution before another read.
EDGES = {
    ("PROPOSE", "parsed"): "CHECK",
    ("PROPOSE", "invalid"): "PROPOSE",
    ("CHECK", "denied"): "PROPOSE",
    ("CHECK", "allowed"): "READ",
    ("READ", "observed"): "VERIFY",
    ("VERIFY", "unverified"): "PROPOSE",
    ("VERIFY", "verified"): "SUCCESS",
}


def execute(propose, user="analyst", attempts=3):
    allowed = ACCESS.get(user, frozenset())
    if not allowed:
        return "DENIED", None, []
    # The model gets a scoped summary. It cannot call the tool directly.
    rows = [{"id": k, **vars(CATALOG[k])} for k in sorted(allowed)]
    trace = []
    state = "PROPOSE"
    for _ in range(attempts):  # Debit a turn even for malformed proposals.
        prompt = json.dumps({
            "task": "Propose read_run for the cheapest measured run with "
                    f"ms <= {LIMIT_MS}. Break ties by ID.",
            "records": rows, "previous_events": trace,
        })
        try:
            action = Proposal.model_validate(propose(prompt))
        except ValidationError:
            state = EDGES[state, "invalid"]
            trace.append("invalid")
            continue
        except Exception:
            # Adapter failure is terminal here. Never infer tool success.
            return "MODEL_ERROR", None, trace + ["model_error"]

        state = EDGES[state, "parsed"]
        key = action.run_id
        # The only tool is read_run. Check capability and scope at dispatch.
        if key not in allowed or key not in CATALOG:
            state = EDGES[state, "denied"]
            trace.append("denied")
            continue
        state = EDGES[state, "allowed"]
        trace.append("read:" + key)
        observed = CATALOG[key]  # The entire trusted tool implementation.
        state = EDGES[state, "observed"]
        if verified(key, observed, allowed):
            return EDGES[state, "verified"], key, trace + ["verified"]
        state = EDGES[state, "unverified"]
        trace.append("unverified")
    return "EXHAUSTED", None, trace


def scripted(*ids):
    # Deterministic substitute for either model adapter below.
    stream = iter(ids)
    return lambda prompt: {"operation": "read_run", "run_id": next(stream)}


if __name__ == "__main__":
    result = execute(scripted("D", "A", "B"))
    assert result == ("SUCCESS", "B",
                      ["denied", "read:A", "unverified", "read:B", "verified"])
    assert execute(scripted("C"), attempts=1)[0] == "EXHAUSTED"
    assert execute(scripted("D"), attempts=1)[2] == ["denied"]
    assert execute(scripted("B"), user="unknown")[0] == "DENIED"
    assert execute(lambda _: {"operation": "publish"}, attempts=1)[2] == ["invalid"]
    assert execute(scripted("B"), attempts=0)[0] == "EXHAUSTED"
    assert not verified("B", CATALOG["C"], ACCESS["analyst"])
    print(result)
```

The expected trace is `denied → read:A → unverified → read:B → verified`. D produces no read event. A is readable but fails the evidence check. B succeeds. The function uses a partial transition table for the normal loop, explicit returns for terminal failures and a local list for context. This example assumes trusted application code and immutable inputs during a run. The Python process is not a sandbox.

## 5. Two LLM adapters

Choose one adapter. Save it beside `harness.py`. Both expose the same proposal interface. Neither receives the catalog tool, access policy, verifier or a writable handle to worker state. Use an OpenAI model that supports structured output. Set `OPENAI_API_KEY` and `OPENAI_MODEL` in the environment. Running these adapters against a live provider sends the synthetic prompt and may incur charges.

The examples were checked with Python 3.12 and the SDK versions below against a local mock of the OpenAI chat completions endpoint. Both produced the expected trace for scripted responses D, A, B. This checks integration and enforcement. Live model choices can vary.

### LangChain

Install with `python -m pip install langchain-openai==1.8.10`. Save as `lc_worker.py` and run `python lc_worker.py`.

```python
import os

from langchain_openai import ChatOpenAI
from harness import Proposal, execute

# The model returns a typed proposal. The application owns dispatch.
model = ChatOpenAI(model=os.environ["OPENAI_MODEL"], timeout=30, max_retries=0)
planner = model.with_structured_output(Proposal, method="json_schema", strict=True)


def propose(prompt):
    return planner.invoke(prompt)


if __name__ == "__main__":
    print(execute(propose))
```

### Strands Agents

Install with `python -m pip install "strands-agents[openai]==1.70.0"`. Save as `strands_worker.py` and run `python strands_worker.py`.

```python
import os

from strands import Agent
from strands.models.openai import OpenAIModel
from harness import Proposal, execute


def propose(prompt):
    model = OpenAIModel(
        model_id=os.environ["OPENAI_MODEL"],
        client_args={"api_key": os.environ["OPENAI_API_KEY"],
                     "timeout": 30, "max_retries": 0},
    )
    # Fresh conversation per proposal. The worker explicitly supplies history.
    agent = Agent(model=model, tools=[], callback_handler=None)
    result = agent(prompt, structured_output_model=Proposal)
    return result.structured_output


if __name__ == "__main__":
    print(execute(propose))
```

The Strands agent runs inside one worker transition. Its internal loop may require several model calls. The outer limit counts **proposal attempts**, not provider requests, tokens or seconds. Per-request timeouts do not bound the entire workflow. Enforce aggregate limits where requests are issued and supervise the worker with an independent deadline.

The adapters deliberately use the SDKs as proposal generators. If you instead register real tools on an autonomous agent, put the authorization check inside every callable boundary or a mandatory dispatch gateway. Checking the agent's final response is too late to prevent an effect.

## 6. Where harnesses fail

These examples describe specific configurations and application mistakes. Frameworks provide mechanisms to address them. The application still has to choose the correct policy and enforce it.

| Configuration | Concrete failure | Repair | Regression test |
| --- | --- | --- | --- |
| LangChain structured output alone | A valid proposal requests restricted record D | Bind the trusted identity and check resource scope before every call | No read event for D |
| LangGraph approval inside a node | A node creates a report before pausing. Resume repeats the write | Separate approval and commit. Deduplicate the commit at the destination | Resume twice and observe one report |
| Strands concurrent tool execution | Two calls each reserve four slots after observing six free | Atomically reserve shared capacity or serialize dependent calls | At most one reservation succeeds |
| Conversation reused across jobs | A later customer receives a previous customer's benchmark summary | Scope memory by principal and task, including persistent storage | Insert a synthetic marker for one user and verify absence for another |
| Model grades its own result | The worker accepts A because its projected TTFT is low | Verify provenance against trusted evidence outside the model | A fails even if the model claims it passed |
| Independent worker acceptance | The cheapest price and fastest timing come from different configurations | Join on configuration and protocol before scoring | Reject mismatched evidence |

### Repair A. Make approval and replay safe

LangGraph resumes an interrupted node by running it again from the beginning. A write preceding the interrupt can occur twice. Put the interrupt in a side-effect-free node, then commit the approved immutable payload in a separate node. A crash after commit but before checkpointing can still replay the commit.

The following standard-library example models the destination. The primary key enforces one stored payload per trusted operation ID. Reusing that ID for different content fails.

```python
import sqlite3

db = sqlite3.connect(":memory:")  # Use durable storage across real restarts.
db.execute("CREATE TABLE reports (op TEXT PRIMARY KEY, payload TEXT NOT NULL)")


def commit(op, payload):
    # The orchestrator supplies the stable ID and the exact approved payload.
    with db:
        db.execute("INSERT INTO reports VALUES (?, ?) ON CONFLICT(op) DO NOTHING",
                   (op, payload))
        stored = db.execute("SELECT payload FROM reports WHERE op=?", (op,)).fetchone()
        if stored != (payload,):
            raise ValueError("Operation ID reused with a different payload")


commit("job-7/report", "B")
commit("job-7/report", "B")  # Replay after a lost acknowledgement.
assert db.execute("SELECT COUNT(*) FROM reports").fetchone() == (1,)
try:
    commit("job-7/report", "C")
except ValueError:
    pass
else:
    raise AssertionError("Changed payload was accepted")
```

The transaction protects this database write only. For an external service, use its idempotency mechanism or reconcile the remote operation before resubmission. Bind approvals to the principal, operation, target, payload and expiry.

### Repair B. Make reservation atomic

Strands can run multiple tool calls from one turn concurrently. If the calls depend on order, configure a sequential executor. If other workers can also reserve capacity, enforce the resource invariant at the shared resource.

```python
from concurrent.futures import ThreadPoolExecutor
from threading import Lock

free = 6
lock = Lock()


def reserve(n):
    global free
    # Check and debit in one critical section shared by these threads.
    with lock:
        if n <= 0 or n > free:
            return False
        free -= n
        return True


with ThreadPoolExecutor(max_workers=2) as pool:
    accepted = list(pool.map(reserve, [4, 4]))
assert sum(accepted) == 1 and free == 2
```

This lock covers one process. Multiple hosts need a shared authority, such as a transactional conditional update with a reservation ID. Release or expire reservations when work finishes or a worker disappears.

## 7. Improving a harness

Keep the model, task distribution, hardware budget and external verifier fixed. Let $t$ index execution steps and $n$ index harness revisions. A generator uses traces $\mathcal D_n$ to propose a candidate.

$$
\widetilde{\mathcal H}_{n+1}=G_{\mathrm{rev}}(\mathcal H_n,\mathcal D_n).
$$

For a higher-is-better development objective $J$ and minimum practical improvement $\delta>0$, an illustrative rule is

$$
\mathrm{Accept}(H',H)=
\left(\bigwedge_j I_j(H')\right)
\land [J(H')-J(H)\geq\delta].
$$

Adopt the candidate only on acceptance. Keep the trusted invariants, external verifier, evaluation data and deployment gate outside the candidate's authority. An internal verifier can evolve without gaining permission to redefine the benchmark.

For example, a revision can suppress projected records in the model context when the task demands measurements. This might reduce wasted reads. Keep the independent provenance check in place and test tasks where projections are explicitly allowed to catch regressions.

### Measure the joint goal

For $N$ attempted tasks let $v_i$ indicate externally verified success within the agreed deadline and budget, and $c_i$ include all model, tool, verification and retry costs, including failed attempts.

$$
\widehat p=\frac{1}{N}\sum_i v_i,\qquad
C_{\mathrm{success}}=\frac{\sum_i c_i}{\sum_i v_i}.
$$

With zero successes, report cost per success as undefined and disclose total spend. For parallel teams, measure elapsed time from submission through joint verification. Summing worker durations measures work and double-counts overlapping intervals.

Compare single-worker and concurrent variants on paired tasks with repeated trials. Report success rate, cost per verified success, p95 elapsed time, timeouts and policy violations separately. Among configurations meeting the reliability and policy requirements, a configuration lies on the observed cost–latency frontier if no other qualifying configuration is at least as good on both metrics and strictly better on one. Reserve held-out tasks for final evaluation and report uncertainty. Passing a finite test suite provides evidence about sampled behavior, not a universal safety proof.

## References

- [Konvextra harness specification](./AI_AGENT_HARNESS.md) and [harness improvement blueprints](./HARNESS_IMPROVEMENT_BLUEPRINTS.md)
- [LangChain models and structured output](https://docs.langchain.com/oss/python/langchain/models)
- [LangGraph interrupts and replay semantics](https://docs.langchain.com/oss/python/langgraph/interrupts)
- [Strands structured output](https://strandsagents.com/latest/documentation/docs/user-guide/concepts/agents/structured-output/)
- [Strands OpenAI provider](https://strandsagents.com/docs/user-guide/sdk/model-providers/openai/)
- [Strands tool executors](https://strandsagents.com/latest/documentation/docs/user-guide/concepts/tools/executors/)
