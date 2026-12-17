# Research report

## Question

# Research question

What are the main differences between a **Konvextra-shaped worker** (explicit Δ, tools return observations only) and a **single LangChain `create_agent` loop** without an independent completion check?

Use only the notes in `data/notes/` when drafting the answer.

## Findings

Konvextra workers separate proposals (DECIDE) from trusted Δ transitions; minimal LangChain agent loops can stop without verifying goals.

## Sources

## data/notes/konvextra_worker.md

# Konvextra worker (condensed)

A worker is W = (S, C, Σ, Δ, s₀, F). The LLM proposes at DECIDE states; trusted code applies Δ using guards and tool outcomes. Tools return observations; they do not assign the worker control state.

Terminal SUCCESS requires explicit evidence in context (e.g. critique satisfied), not merely a final model string.

## data/notes/lan
