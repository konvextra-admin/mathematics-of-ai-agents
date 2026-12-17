# Welcome to Konvextra Agents

**Building agents is getting easier. Making them reliable in production is not.**

AI agents can write software, automate business processes and interact with external systems. But several problems remain:

- **Cost:** Repeated LLM calls, growing context windows, unnecessary tool calls and retries can make execution expensive and difficult to budget.
- **Hallucinations:** Agents can produce incorrect results, make unsupported assumptions or report completion without satisfying the original objective.
- **Pilot-to-production gap:** Agents that perform well in controlled demonstrations can struggle with real-world data, exceptions, security requirements and operational scale.
- **Human overhead:** Reviewing outputs, correcting mistakes and restarting failed workflows can erode the productivity gains agents promise.

These are documented industry challenges, not just limitations of individual models. See [Measuring Agents in Production](https://arxiv.org/abs/2512.04123) and [G2's 2026 AI Agents Report](https://sell.g2.com/g2-2026-ai-agents-insight-report).

## The Engineering Problem

[Claude Code](https://code.claude.com/docs/en/how-claude-code-works) and [OpenAI Codex](https://developers.openai.com/blog/codex-as-a-platform) are powerful agentic systems. Both provide context management, tool execution and security controls. However, these capabilities do not by themselves establish application-specific correctness.

| Limitation | Example |
|---|---|
| Implicit execution behavior | An agent reports completion without meeting the task's acceptance criteria. |
| Context management | Relevant information can be lost during context compaction or omitted from subsequent model calls. |
| Instructions versus enforcement | Asking an agent to test before committing does not independently enforce that requirement. |
| Inconsistent abstractions | Agents, skills, hooks and tools have different semantics across ecosystems. |
| Security and authorization | Access to a tool does not imply permission to perform every operation it exposes. |

A more capable LLM can help, but it does not eliminate the need to engineer the system around it. OpenAI's own [work on harness engineering](https://openai.com/index/harness-engineering/) illustrates the importance of explicit testing, validation and mechanical constraints.

## The Konvextra Approach

At [Konvextra](https://www.konvextra.com), we use a framework-independent mathematical model to reason about agent behavior, composition and context.

| Agent type | Mathematical abstraction |
|---|---|
| **Orchestrator** | Directed Acyclic Graph (DAG) |
| **Worker** | Extended Finite-State Machine (EFSM) |

Our model also formalizes context, tools, hooks, skills and MCP servers. The goal is to make agent behavior easier to constrain, verify and reason about, while reducing unnecessary reliance on LLMs for deterministic operations.

We are building Konvextra Workspace and Studio around natural-language agent construction, migration from existing frameworks and reliable pipeline execution.

## Formalize and synthesize agents (Cursor)

This repository includes **project skills** and documentation that turn Cursor skills, hooks, tools, MCP server configs, and agent source trees into Konvextra **formal specifications** (`*-formalized.md`) and, optionally, **LangChain or Strands** modules with integration manifests.

**Start with the how-to guide:** [formalize_sdk_agents/README.md](./formalize_sdk_agents/README.md) — step-by-step use of the ten `/formalize-*` and `/synthesize-*` commands, hooks, and the agent tier. Claude Code–style skills are covered as **input examples** only ([CLAUDE_SKILL_EXAMPLE.md](./formalize_sdk_agents/CLAUDE_SKILL_EXAMPLE.md)); this repository does not ship a `.claude/skills/` tree.

If you skip formalization and rely on implicit agent loops, read [PROBLEM_WITH_AGENTS.md](./PROBLEM_WITH_AGENTS.md) for common failure patterns (ordering, completion vs correctness, instructions vs enforcement). For harness-level pitfalls and adapter guidance, see [AI_AGENT_HARNESS.md](./AI_AGENT_HARNESS.md).

## Start Here (theory)

**[KONVEXTRA_AGENTS.md — The Konvextra Agent Model](./KONVEXTRA_AGENTS.md)**

Mathematical definitions, diagrams and Python examples comparing conventional agent implementations with formalized alternatives. Goal-directed refinement (**W_G**: plan–implement–evaluate with explicit acceptance and budget) is in §2 (Goal-directed workers) and [goal-directed-efsm.md](./formalize_sdk_agents/reference/goal-directed-efsm.md).

**[konvextra_ml_analysis](./konvextra_ml_analysis/README.md)** — supervised through RL as **W_G** specializations; ImageNet and RLHF examples; gradient optimizers; differentiable programming vs agent boundaries; runnable code under `konvextra_ml_analysis/examples/` (including [CartPole classic RL vs weight-space](./konvextra_ml_analysis/examples/cartpole/CARTPOLE_W_G.md); install via `examples/requirements.txt`).

[KONVEXTRA_AGENTS.md](./KONVEXTRA_AGENTS.md) describes our public mathematical foundations for agents, not Konvextra's internal product implementation.

---

[Konvextra](https://www.konvextra.com) — Intelligence without limitations.
