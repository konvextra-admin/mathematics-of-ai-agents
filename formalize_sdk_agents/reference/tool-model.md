# Tool model (Konvextra condensed)

Source of truth: [KONVEXTRA_AGENTS.md](../../KONVEXTRA_AGENTS.md) Section 5 (and §3 for environment coupling). Working reference for formalizing tools (Python modules, SDK tool specs, markdown tool descriptions).

## Tool signatures

**Pure observation** (environment unchanged for modeling purposes):

```text
T : X → O
```

| Symbol | Meaning |
|--------|---------|
| X | Input domain (arguments, request body) |
| O | Outcome domain (success/failure + payload) |

**Environment-dependent** (read/write external state):

```text
T : X × Ω → O × Ω′
```

| Symbol | Meaning |
|--------|---------|
| Ω | External environment state (filesystem, DB, APIs) |
| Ω′ | Environment after the operation |

```mermaid
flowchart LR
  X[Input x] --> T[Tool T]
  W[Ω] --> T
  T --> O[Outcome o]
  T --> V[Ω′]
```

Examples: read document → observation only; write file → Ω changes.

## Outcome vs worker Δ

The tool returns **o** (and possibly updates **ω**). The worker chooses **sₜ₊₁** and **cₜ₊₁**:

```text
(oₜ, ωₜ₊₁) = T(xₜ, ωₜ)    # or T(xₜ) when Ω is abstracted away
eₜ = event carrying oₜ or failure
(sₜ₊₁, cₜ₊₁) = Δ(sₜ, cₜ, eₜ)
```

**Design rule:** Tools must not set control state, retry policy, or terminal success. Bad pattern: `read_document(path, context)` mutating `context["state"]` (KONVEXTRA §5).

Authorization for **which** `x` is allowed belongs at the worker boundary ([§9](../../KONVEXTRA_AGENTS.md)); `T` assumes inputs are already permitted for formalization unless the spec embeds policy (then split policy vs `T` in the mapping).

## ReadOutcome pattern

Explicit, testable outcomes separate from control flow:

```python
# Annotated reference — no production claim.


class ReadOutcome:
  def __init__(self, ok, text=None):
    # Step 1: pack ok flag and optional payload only.
    self.ok = ok
    self.text = text


def read_document(path):
  # Step 1: attempt external read only.
  # Step 2: return structured outcome; do not touch worker state.
  try:
    return ReadOutcome(True, read_text(path))
  except OSError:
    return ReadOutcome(False)


# Worker owns Δ:
outcome = read_document(path)
if outcome.ok:
  context["text"] = outcome.text
  state = "SUMMARIZE"
else:
  state = "FAILURE"
```

Formalize **O** as a schema (fields, invariants): e.g. `ok: bool`, optional `text`, optional `error_code`.

## Events from tools

| Event kind | Example id | Notes |
|------------|------------|--------|
| Call requested | (proposal) | Untrusted until §9 guard |
| Call completed | `TOOL_RESULT` | `o` in c |
| Call failed | `TOOL_FAIL` | Exception, timeout, denied |
| Environment tick | (implicit) | ω update; often folded into same event as result |

## Nondeterminism and failure

Real tools may be nondeterministic or partial. Formalization should list:

- Deterministic core of `T` (what must hold for tests)
- Failure modes (network, auth, validation) as distinct **O** variants
- Whether Ω is modeled or abstracted to `X → O` only

## MCP and skills

- **MCP tools** are instances of `T` reached through server M; capability set is **Cap(M)** (see [mcp-model.md](mcp-model.md)).
- **Skill scripts** invoked as tools: same split—script exit/output → **O**; skill outer loop owns Δ.

## Framework adapters (proposal only)

Register tools at the **worker driver**, not as unconstrained inner-agent tools ([AI_AGENT_HARNESS.md](../../AI_AGENT_HARNESS.md) §5). Each call: check `a ∈ A_allowed(q, c)`, then invoke `T`, then `Δ` on `TOOL_RESULT` / `TOOL_FAIL`.