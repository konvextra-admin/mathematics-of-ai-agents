# Synthesis manifest: sample-diagnostic-hook

## Provenance

| Formalized source | `formalize_sdk_agents/examples/sample-hook-formalized.md` |
| Framework | plain Python (langchain/strands N/A) |
| Module | `sample-hook-synthesized.py` |

## Ingress / egress

| `on_event(event_id, state, c, observation)` | `{"continue": true}` — non-blocking diagnostic |

## Wiring

```python
hook_out = on_event("postToolUse", worker_state, worker_c, tool_observation)
# Worker Δ continues regardless; hook_out["continue"] False only for deny gates
```