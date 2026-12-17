# Konvextra worker (condensed)

A worker is W = (S, C, Σ, Δ, s₀, F). The LLM proposes at DECIDE states; trusted code applies Δ using guards and tool outcomes. Tools return observations; they do not assign the worker control state.

Terminal SUCCESS requires explicit evidence in context (e.g. critique satisfied), not merely a final model string.