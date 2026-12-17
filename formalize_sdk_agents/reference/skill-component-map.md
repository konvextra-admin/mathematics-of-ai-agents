# Cursor SKILL.md → EFSM component map

Use this table when building the **Skill component mapping** section of `*-formalized.md`. Map every major heading or workflow block from the input file to at least one row.

Applies to **Cursor** `.cursor/skills/.../SKILL.md`, **Claude Code**–shaped procedure markdown (YAML `name` / `description` → provenance and **c₀** framing only, not control states), and other vendored skill files.

## Core mapping

| Skill markdown component | EFSM component | Formalization notes |
|--------------------------|----------------|---------------------|
| YAML `name` | Skill id / sub-EFSM label | Stable identifier for K in diagrams and code |
| YAML `description` | Initial task framing in c₀; scope of K | What triggers invocation; not a control state by itself |
| `disable-model-invocation` | Parent invocation policy | If true: K runs only on explicit attach; model as event source for START optional |
| Title (`# ...`) | Human label | Documentation only unless it defines a terminal goal |
| `## Instructions` / `## Quick start` | Default path through Sₖ | Linear steps → ordered states |
| Numbered workflow steps | States sᵢ and default transitions | One state per enforceable stage when possible |
| Bullet lists under a step | Micro-actions or c updates in same state | Split into separate states only if guards differ |
| Checklists (`- [ ]`) | Fields in Cₖ (progress flags) or guards | e.g. `c.check_parse_done`; leaving state requires guard |
| `## Examples` | Sample traces through Δ | Use to validate transitions; not executable |
| `## Additional resources` / linked files | External context X_ext | Reads become TOOL_RESULT events |
| Conditional workflow (“If X → …”) | Branching guards on Δ | Document both branches; shared merge states |
| “Run `python scripts/...`” | Deterministic transition | Event SCRIPT_OK/FAIL; script output → c |
| `scripts/` directory | Tool T or internal Δ steps | Prefer explicit SCRIPT_* events |
| Tool / MCP mentions | Σₖ tool events; capabilities set | Distinguish discovery vs permitted calls (KONVEXTRA §8) |
| Hooks / pre-commit / validations | Side effects with guards | Must not choose sₜ₊₁ unless skill explicitly delegates |
| Success / failure / abort wording | Fₖ and entry guards | Require evidence (tests, validation fn) where skill implies it |
| “Ask the user” / AskQuestion | State AWAIT_USER_INPUT | Event USER_RESPONDED updates c |
| Templates (output format) | P(s,c) for DECIDE states | Shapes LLM context, not Δ |
| Anti-patterns section | Non-admissible transitions | Document what Δ must reject |
| Iterative “repeat until” / repair loops | W_G-style PLAN–IMPLEMENT–EVALUATE or sub-leg | Map steps to macro states; gap if **B** or **A** missing ([goal-directed-efsm.md](goal-directed-efsm.md)) |
| “If tests pass” / acceptance criteria | EVALUATE + **A(y,g)** | Require trusted test observation, not model assertion |

## Control-state naming convention

Prefer `UPPER_SNAKE` ids derived from workflow:

- `INGEST`, `PLAN`, `DECIDE`, `EXECUTE_TOOL`, `VALIDATE`, `AWAIT_USER`, `SUCCESS`, `FAILURE`, `ABORT`

Mark **DECIDE** states where an LLM proposal is allowed; all other states should be deterministic given c.

## Context field naming convention

| Field kind | Example keys in Cₖ |
|------------|-------------------|
| Inputs | `task`, `input_path`, `user_options` |
| Counters | `attempts`, `max_attempts` |
| Observations | `last_tool_result`, `validation_passed` |
| Proposals | `last_proposal` (untrusted until guard passes) |
| Output | `artifact_path`, `status_message` |

## Instruction-only vs executable

| Signal in skill file | Classification |
|----------------------|----------------|
| Prose “you should …” without script, guard, or checklist | Instruction-only (risk) |
| Explicit command to run with expected exit behavior | Executable → Δ |
| Validation loop with max retries | Executable EFSM cycle |
| Single `ask_model(...)` returning final answer | Instruction-only unless tests/validation follow |

List instruction-only regions in **Gaps and instruction-only risks** in the output.