# Formalized skill: verified-change (Claude Code exemplar)

## Provenance

| Field | Value |
|-------|--------|
| Source | `formalize_sdk_agents/examples/claude-verified-change-skill.md` (representative `.claude/skills/verified-change/SKILL.md`) |
| Formalized | `formalize_sdk_agents/examples/claude-verified-change-skill-formalized.md` |
| Date | 2025-12-17 |
| Implementation framework | (pending HiTL) |
| Model reference | [KONVEXTRA_AGENTS.md](../../KONVEXTRA_AGENTS.md) §7; [PROBLEM_WITH_AGENTS.md](../../PROBLEM_WITH_AGENTS.md) Example 2 |

## Informal summary

Instruction-only Claude Code skill: edit, test, commit on pass, else repair loop. Formalization extracts a proposed sub-EFSM **K** with explicit test and commit guards; several steps remain instruction-only without harness enforcement.

## EFSM specification

### Tuple

```text
K = (Sₖ, Cₖ, Σₖ, Δₖ, sₖ₀, Fₖ)
```

- **Sₖ:** MODIFY, RUN_TESTS, EVALUATE, COMMIT, REPAIR, SUCCESS, FAILURE
- **Cₖ:** change_made, test_result, attempts, commit_hash (optional)
- **Σₖ:** START, TEST_PASS, TEST_FAIL, COMMIT_OK, COMMIT_FAIL
- **sₖ₀:** MODIFY
- **Fₖ:** SUCCESS, FAILURE

### State inventory

| State | Intent | Context read | Context write | Admissible events |
|-------|--------|--------------|---------------|-------------------|
| MODIFY | Apply code edits | — | change_made | START |
| RUN_TESTS | Execute suite | — | test_result | TEST_PASS, TEST_FAIL |
| EVALUATE | Branch on tests | test_result | — | TEST_PASS, TEST_FAIL |
| COMMIT | Commit if allowed | test_result | commit_hash | COMMIT_OK, COMMIT_FAIL |
| REPAIR | Fix after fail | attempts | attempts++ | START → MODIFY |
| SUCCESS | Terminal ok | commit_hash | — | — |
| FAILURE | Terminal fail / bound | attempts | — | — |

### Transition table

| From | Event / guard | Context update | To |
|------|---------------|----------------|-----|
| MODIFY | START | change_made := true (weak) | RUN_TESTS |
| RUN_TESTS | TEST_PASS | test_result := pass | EVALUATE |
| RUN_TESTS | TEST_FAIL | test_result := fail | EVALUATE |
| EVALUATE | test_result pass | — | COMMIT |
| EVALUATE | test_result fail ∧ attempts < max | — | REPAIR |
| EVALUATE | test_result fail ∧ attempts ≥ max | — | FAILURE |
| COMMIT | COMMIT_OK | commit_hash | SUCCESS |
| COMMIT | COMMIT_FAIL | — | FAILURE |
| REPAIR | repair done | attempts += 1 | MODIFY |

### State diagram

```mermaid
flowchart LR
  MODIFY --> RUN_TESTS
  RUN_TESTS --> EVALUATE
  EVALUATE -->|pass| COMMIT
  EVALUATE -->|fail| REPAIR
  REPAIR --> MODIFY
  COMMIT --> SUCCESS
  EVALUATE -->|max attempts| FAILURE
```

## Goal-directed specification (W_G) overlay

This sub-skill **K** covers the IMPLEMENT–EVALUATE–repair fragment of a larger **W_G**; parent worker supplies **G** and global **B**.

| Macro | States in K |
|-------|-------------|
| IMPLEMENT | MODIFY, RUN_TESTS |
| EVALUATE | EVALUATE |
| PLAN (replan) | REPAIR → MODIFY |

| Component | In K |
|-----------|------|
| E | `test_result` observation |
| A | pass → COMMIT path; fail → REPAIR or FAILURE |
| B | **Not in source skill** — gap |

See [goal-directed-efsm.md](../../reference/goal-directed-efsm.md).

## Skill component mapping

| Source (Claude skill) | EFSM role | Notes |
|-----------------------|-----------|-------|
| YAML `name` | Skill id | verified-change |
| YAML `description` | c₀ framing | Not executable |
| Step 1 Modify | MODIFY | Instruction-only until tool/script bound |
| Step 2 Execute tests | RUN_TESTS | Needs trusted TEST_PASS/FAIL observation |
| Step 3 If pass commit | EVALUATE → COMMIT | Guard must be code, not model text |
| Step 4 Repair and repeat | REPAIR loop | **max** not in source — gap |

## Gaps and instruction-only risks

| Issue | Risk | Recommendation |
|-------|------|----------------|
| No `max_attempts` in source | Unbounded REPAIR loop | Add `max_revisions` to **Cₖ** in parent **W** |
| “If tests pass” | Model may assert pass without observation | Require `test_result` from tool **T_test** |
| Commit step | Instruction-only | Hook on `pre-commit` or deny **Δ** without TEST_PASS |
| Coverage | Tests pass ⇏ requirements met | Separate verification **K** or scope check |

## Non-goals

- Not a commit hook implementation
- Does not duplicate Anthropic’s `.claude/` install layout in this repository

## Next step

`/synthesize-skill formalize_sdk_agents/examples/claude-verified-change-skill-formalized.md --framework langchain` after HiTL reference section is completed.