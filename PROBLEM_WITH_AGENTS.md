# Section 01 - Fundamental Problems with AI Agents

## Motivation

AI coding agents such as Claude Code and Codex have made it possible to develop software much faster. However, as the amount of generated code increases, so does the amount of code that needs to be reviewed, validated and tested.

The bottleneck is increasingly shifting from writing code to establishing that the code is correct.

- In [Stack Overflow's 2025 developer survey](https://survey.stackoverflow.co/2025/ai), 66% reported frustration with almost-correct AI solutions and 45% reported more time-consuming debugging of AI-generated code.
- In [Sonar's November 2026 developer survey](https://www.sonarsource.com/company/press-releases/sonar-releases-2027-developer-survey-report/), 76% of respondents said they generate AI code faster than they can verify it. The proportion spending more time reviewing code than creating it rose from 18% before AI adoption to 53% at the time of the survey.

These are self-reported findings, not evidence that every developer or project has become slower. The issue is that faster code generation does not necessarily translate into faster delivery of reliable software.

For example, suppose an engineering team goes from producing 10 changes per day to 30, while its review capacity remains at 15 changes per day. Assuming comparable changes and review effort, the team now accumulates 15 unreviewed changes per day.

This is not just a productivity issue. It is a business issue: more review, rework, inference costs and potential production failures.

Modern agent frameworks make it easy to connect LLMs to tools, delegate tasks and automate processes. There is a difference between automating a process and being able to reason precisely about its behavior.

Below are some small, scoped examples of where that distinction matters. The execution traces are illustrative, not reported failures of specific products. Functions not defined in a snippet are assumed to be supplied by the application.

## Example 1 - Hello agents

Consider two coding agents with the same:

1. Model M
2. Prompt P
3. Tools T
4. Skills S
5. Hooks H

Both agents have access to the same operations, but consider the following execution orders:

```python
# Agent A
edit_code()
run_tests()
pre_commit_hook()
commit()
```

```python
# Agent B
edit_code()
pre_commit_hook()
commit()
run_tests()
```

Assume the tests fail, neither test invocation automatically stops execution, and the hook only records an event. Agent B commits before discovering the failure. Agent A discovers the failure first, but still commits if no code checks the result.

The intended requirement was not simply to run tests and commit. It was to commit **only if the tests passed**.

Having identical components is insufficient to describe the semantics of a workflow. Agent harnesses provide mechanisms for shaping execution, but a list of available components does not specify their ordering, conditions or failure behavior.

## Example 2 - Claude Code skills describe procedures

Consider the following `.claude/skills/verified-change/SKILL.md`:

```markdown
---
name: verified-change
description: Modify code, test it and commit the verified changes.
---

1. Modify the relevant source files.
2. Execute the unit test suite.
3. If all tests pass, commit the changes.
4. Otherwise, repair the code and repeat.
```

This instruction-only skill describes a useful procedure. However:

- The instructions alone do not enforce the ordering on every invocation.
- Passing the tests does not establish that the tests cover the intended requirements.
- The model may misinterpret a tool result or report success without sufficient evidence.
- There is no explicit retry limit or failure outcome.

[Anthropic's own configuration guidance](https://claude.com/resources/articles/steering-claude-code-skills-hooks-rules-subagents-and-more) distinguishes reusable instructions in skills from event-driven hooks that can enforce checks. Skills can also include executable scripts. The distinction here is between describing a procedure and enforcing it, not an argument against using skills.

The same issue applies to instruction files such as Codex's `AGENTS.md`:

```markdown
Always run the full test suite before committing.
Never commit if any tests fail.
```

These are useful instructions, but are not themselves a protected commit gate. [OpenAI's guidance on Codex code review](https://developers.openai.com/blog/custom-code-review-rules-for-codex) likewise distinguishes review guidance from required checks, branch protections and approvals.

## Example 3 - LangChain loops are not correctness specifications

```python
from langchain.agents import create_agent

agent = create_agent(
    model=model,
    tools=[edit_code, run_tests],
)
```

Consider two possible executions of a basic model-driven loop without an independent completion check:

| Step | Trace A | Trace B |
|---|---|---|
| 1 | Edit code | Edit code |
| 2 | Run tests: PASS | Run tests: FAIL |
| 3 | Return final answer | Return final answer |

Both can terminate. Only the first satisfies the stated testing requirement.

For a task τ:

```text
Terminated(τ) ⇏ GoalSatisfied(τ)
```

LangChain provides [middleware and agent configuration](https://docs.langchain.com/oss/python/langchain/agents) to control execution. The minimal configuration above does not independently define what constitutes a successful repair.

Reliable software needs to distinguish successful completion, failure and cancellation. A final model response is not proof of task completion.

## Example 4 - AI-generated code and tests can agree on the wrong answer

Suppose the requirement is to grant free shipping on orders of **$100 or more**. An agent generates the following implementation and tests:

```python
def free_shipping(total):
    return total > 100


def test_free_shipping():
    assert free_shipping(150)
    assert not free_shipping(50)
```

Both assertions pass. The implementation is still wrong at the boundary:

```python
assert free_shipping(100)  # Fails
```

The intended comparison is `total >= 100`.

Generating implementation code and tests from the same model can introduce correlated errors. A second model may also miss the same requirement. Independent acceptance criteria and boundary tests still matter.

**Business impact:** incorrect pricing, billing or eligibility decisions can reach production even when a test suite passes.

## Example 5 - Verification results can become stale

Consider an agent that has already tested a change but then makes another edit:

```python
edit_code()               # Revision 1
passed = run_tests()      # Revision 1 passes

edit_code()               # Revision 2

if passed:
    commit()              # Commits revision 2
```

The boolean `passed` is accurate for revision 1, but says nothing about revision 2. Even a deterministic check can produce an incorrect decision when it consumes outdated evidence.

The question is not just whether a test passed, but **which exact version of the code was tested**.

The same problem occurs when separate coding, testing and review agents operate on different versions of an artifact.

**Business impact:** a change can pass a verification stage and still introduce an untested production regression.

## Example 6 - Conversation history is not application state

Suppose an agent is asked to update customer records belonging to account 42 only. Earlier in the conversation it retrieves the following context:

```python
account_scope = 42
customer = {"id": 107, "account_id": 42}
```

After several model calls, the next invocation might receive only a condensed task summary:

```python
messages = [
    {"role": "user", "content": "Update the customer address."}
]

proposal = model.invoke(messages)
```

The model input above no longer identifies the account or customer. If an application executes a proposed update without independently checking the target, the operation can affect the wrong record.

Even if every message were retained, data retrieved from an external system could have changed since it was read.

This illustrates three different concerns:

| Information | Example |
|---|---|
| Application state | The account and customer associated with this task |
| External context | The current customer record in a database |
| Model context | The information supplied to the LLM for this invocation |

Context compaction, retrieval and summarization are valuable for reducing token costs. They should not be confused with maintaining correct application state or enforcing access restrictions.

**Business impact:** incorrect updates, data isolation failures and expensive manual reconciliation.

## Example 7 - Retry loops are a cost problem

```python
while not run_tests():
    patch = model.invoke("Repair the failing tests.")
    apply_patch(patch)
```

Suppose the actual cause of the failure is an unavailable database rather than a code defect. The agent may continue generating patches, making model calls and running tests without making progress.

An illustrative cost calculation:

| Scenario | Model calls per attempt | Cost per call | Attempts | Model cost |
|---|---:|---:|---:|---:|
| Normal repair | 5 | $0.10 | 2 | $1 |
| Runaway repair | 5 | $0.10 | 200 | $100 |

At 1,000 such runaway tasks, the model cost alone would be $100,000. These are hypothetical values, not provider pricing or observed bills. Tool execution, infrastructure and human review would add further costs.

A timeout or maximum attempt count limits exposure but does not establish that the agent is making progress or that the failure is repairable.

**Business impact:** unpredictable cost per task, unnecessary infrastructure consumption and delayed completion.

## Example 8 - Tool access is not authorization

Consider an agent tasked with preparing a report:

```python
available_tools = [read_report, send_email]

# Illustrative model proposal, not an actual tool invocation.
proposal = {
    "tool": "send_email",
    "recipient": "external@example.com",
    "attachment": "confidential_report.pdf",
}
```

Sending an email may be a valid operation for the tool, but it is not necessarily authorized for this task. A valid tool name and correctly structured arguments do not establish permission to perform the requested operation.

The original user request may be legitimate, and the model may have correctly understood it. The system still needs to control what the agent is permitted to do.

**Business impact:** unauthorized disclosure, compliance exposure and loss of customer trust.

## What is the underlying problem?

| Common assumption | What still needs to be established |
|---|---|
| The agent finished | Did it accomplish the task? |
| The tests passed | Did they test the right behavior and revision? |
| The instructions are clear | Are the critical requirements enforced? |
| The model has context | Is the relevant information complete and current? |
| The agent can retry | Is execution bounded and making progress? |
| The tool is available | Is this particular operation authorized? |

Claude Code, Codex and LangChain provide useful mechanisms for addressing these issues. But adding more instructions, tools, hooks or review agents does not by itself establish that a system is reliable.

We should be able to explain what an agent is expected to do, how its behavior is constrained, what constitutes success and what happens when execution fails.

That is an engineering problem, not just a model capability problem.

[Back to README](README.md)
