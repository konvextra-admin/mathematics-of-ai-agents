# LangChain minimal loop (caution)

`create_agent(model=..., tools=[...])` can terminate after a model message even when a prior tool step failed. Terminated ⇏ goal satisfied unless the harness defines verification states and guards.