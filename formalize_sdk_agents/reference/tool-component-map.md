# Tool spec (.py / .md) → formal component map

Use this table when building the **Tool component mapping** section of `*-formalized.md` (tools). Map signatures, docstrings, and spec sections to **X**, **O**, and **Ω**.

## Python module / function tools

| Source component | Formal component | Formalization notes |
|------------------|------------------|---------------------|
| Function name | Tool id **T** | Stable id in diagrams and `TOOL_RESULT` traces |
| Parameters | **X** fields | One column per argument; types as prose schema |
| Return value | **O** | Prefer structured outcome (ReadOutcome-style) |
| Raised exceptions | **O** failure variant | Map to `TOOL_FAIL`; not silent state change |
| `context` / `state` parameter | **Gap** | Tool must not own Δ; refactor in recommendations |
| Side effects (I/O, HTTP, DB) | **Ω → Ω′** | List external stores touched |
| Pure helpers | Not **T** | Internal to implementation unless exposed as tools |
| `if __name__ == "__main__"` | CLI entry | Optional second **X** (argv) |
| Docstring "Returns" / "Raises" | **O** contract | Copy into outcome table |
| Environment variables | Implicit **Ω** | Document as preconditions on ω |

## Markdown / JSON tool specifications

| Spec section | Formal component | Notes |
|--------------|------------------|--------|
| Tool name / title | Tool id | |
| Description | Exposure text for **P(s, c)** | Not permission |
| Input schema / parameters | **X** | JSON Schema → field table |
| Output schema | **O** | |
| Error codes | **O** variants | |
| "Side effects" / idempotency | **Ω** model | Read-only vs write |
| Examples | Sample traces | Validate **X → O**; not executable proof |
| Auth / scopes | §9 policy | Separate from **T** signature |

## SDK / Cursor dynamic tools

| Component | Maps to |
|-----------|---------|
| Namespace + tool name | Qualified id |
| Input schema (MCP-style) | **X** |
| Handler body | Implementation of **T** |
| Registration list | Discovery set (not **A_allowed**) |

## Context naming convention

| Field kind | Example keys in **X** or **O** |
|------------|--------------------------------|
| Targets | `path`, `record_id`, `url` |
| Payload | `body`, `query`, `content` |
| Status | `ok`, `error_code`, `message` |
| Data | `text`, `records`, `bytes` |

## Environment **Ω** (typical)

| Store | Read | Write |
|-------|------|-------|
| Filesystem | ✓ | optional |
| Process / shell | ✓ | ✓ |
| Remote API | ✓ | optional |
| Worker context **c** | — | **must not** write control fields from **T** |

## Instruction-only vs executable

| Signal | Classification |
|--------|----------------|
| Prose tool description without schema | Instruction-only (risk) |
| Callable with defined inputs/outputs | Executable **T** |
| Model-invoked only, no schema | Formalize proposed **X** from examples; flag gap |

## Worker boundary

| Source mentions | Formal note |
|-----------------|-------------|
| "Updates agent memory" | Should be **Δ** after **O** in c |
| Retries | Worker **c** counter + Δ |
| Permissions | **A_allowed** / hooks, not inside **T** |

List instruction-only regions in **Gaps and instruction-only risks**.