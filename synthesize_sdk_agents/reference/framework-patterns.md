# Framework patterns (LangChain vs Strands)

Source: [AI_AGENT_HARNESS.md §5](../../AI_AGENT_HARNESS.md).

Install pins (illustrative):

```bash
python -m pip install langchain-openai==1.8.10
python -m pip install "strands-agents[openai]==1.70.0"
```

Env: `OPENAI_API_KEY`, `OPENAI_MODEL`.

## DECIDE / proposal only (skills)

**LangChain**

```python
import os
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field


class SummaryProposal(BaseModel):
    summary: str = Field(description="Bounded summary text")


def propose_summary_lc(prompt):
    model = ChatOpenAI(model=os.environ["OPENAI_MODEL"], timeout=30, max_retries=0)
    planner = model.with_structured_output(SummaryProposal, method="json_schema", strict=True)
    return planner.invoke(prompt)
```

**Strands**

```python
import os
from strands import Agent
from strands.models.openai import OpenAIModel
from pydantic import BaseModel, Field


class SummaryProposal(BaseModel):
    summary: str = Field(description="Bounded summary text")


def propose_summary_strands(prompt):
    model = OpenAIModel(
        model_id=os.environ["OPENAI_MODEL"],
        client_args={"api_key": os.environ["OPENAI_API_KEY"], "timeout": 30, "max_retries":0},
    )
    agent = Agent(model=model, tools=[], callback_handler=None)
    result = agent(prompt, structured_output_model=SummaryProposal)
    return result.structured_output
```

Outer `run_skill` / `delta` owns transitions; proposals do not pick next state.

## Tools

**LangChain:** `StructuredTool.from_function(func=tool_core, name=..., description=...)`

**Strands:** `@tool` decorator on wrapper that calls `tool_core`; use sequential executor if ordering matters (harness §6).

## Hooks and MCP gateways

Implement as **plain Python** imported by worker; framework adapters optional for hooks only when hook uses LLM (rare).

## Non-goals

- Autonomous agent with registered live tools and no `permitted_call` / `A_allowed`
- Inner Strands loop counting as outer attempt budget—outer worker counts proposal attempts