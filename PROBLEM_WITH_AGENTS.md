# Section 01 - Fundamental Problems with AI agents


## Motivation

Modern frameworks make it easy to connect LLMs to tools, perform task delegation, and automate processes. There is a difference between
automation and being able to reason precisely about its behavior. Presented below are some small scoped examples to help illustrate some core issues. 

(README link to formal theory here)

### Example 1 - Hello agents

Consider two coding agents with the same
1. Model *M*
2. Prompt *P*
3. Tools *T*
4. Skills *S*
5. Hooks *H* 

```
Agent A: tool(edit) -> tool(test) -> hook(pre-commit) -> tool(commit)
Agent B: tool(edit) -> hook(pre-commit) -> tool(commit) -> tool(test)
```
This examples shows that having identical components is insufficient to describe the semantics of the workflow.
This is crudely addresses by agent harness, but we will see later why harnesses are themselves commonly under-specified. 

### Example 2 - Claude Code Skill Example

consider the YAML based skill below

```
---
name: verified-change
description: modify code, verify the code through unit tests, and commit results

1. Modify the relevant source files
2. Execute the unit test suite
3. If all tests pass, commit the changes
4. Otherwise, refactor code and repeat
---
```
Skills are not a **strictly** enforced procedure, even if they "work* as intended often enough. Here are some flaws

1. No guarantee that *every* invocation of ```/verified-change``` respects this ordering  
2. *all tests* may not include sufficient code coverage as the codebase expands, and the intended goals of the skill drift.
3. Possible the model may incorrectly report tests passing

Anthropic discusses the differences between prompted guidance (what skills traditionally amount to), vs. deterministic hooks

[Claude configuration guidance](https://claude.com/resources/articles/steering-claude-code-skills-hooks-rules-subagents-and-more)

### Example 3 - LangChain loops are not correctness specs 

```
from langchain.agents import create_agent

agent = create_agent(
    model=model,
    tools=[edit_code, run_tests],
)
```

**note: models and tools are assumed defined elsewhere and in scope**

| Step | Trace A | Trace B |
|---|---|---|
| 1 | Edit code | Edit code |
| 2 | Run tests: PASS | Run tests: FAIL |
| 3 | Return final answer | Return final answer |

Both can reach the end of a model-driven loop unless additional controls prevent the second trace. **Returning an answer is not proof that the requested task was accomplished.**

let a task be defined by τ

```Terminated(τ) ⇏ GoalSatisfied(τ)```

Reliable software needs to reliably distinguish successful completion, failure & cancellations
