# Claude Code skills as formalize inputs (examples only)

This repository **does not** ship `.claude/skills/`. Claude Code skills are documented here as **portable input examples** for the same Konvextra **K** formalization as Cursor `SKILL.md`.

Theory contrast: [PROBLEM_WITH_AGENTS.md](../PROBLEM_WITH_AGENTS.md) Example 2. Workflow skill: [.cursor/skills/formalize-skill/SKILL.md](../.cursor/skills/formalize-skill/SKILL.md). Commands: [COMMANDS.md](COMMANDS.md).

## Context

[Claude Code](https://code.claude.com/docs/en/how-claude-code-skills) skills are reusable procedure markdown, typically:

```text
your-project/.claude/skills/<name>/SKILL.md
```

[Anthropic’s configuration guidance](https://claude.com/resources/articles/steering-claude-code-skills-hooks-rules-subagents-and-more) separates **skills** (instructions and optional scripts) from **hooks** (event-driven enforcement). For formalizing hooks, see [HOOK_CONVERT_EXAMPLE.md](HOOK_CONVERT_EXAMPLE.md)—not the Konvextra slash-command meta-hooks in [HOOKS.md](HOOKS.md).

Codex `AGENTS.md` and similar instruction files raise the same “describe vs enforce” issue; see PROBLEM_WITH_AGENTS Example 2 (same section).

## The problem (instruction-only procedures)

The fixture [examples/claude-verified-change-skill.md](examples/claude-verified-change-skill.md) mirrors the verified-change skill discussed in PROBLEM_WITH_AGENTS:

- Steps describe order but do not **enforce** it on every run.
- “If tests pass” is not a trusted guard without a test tool outcome.
- Repair loop has no explicit bound or **FAILURE** terminal in the source.

Formalization makes these gaps visible in **Gaps** and proposes **K** with guards and terminals.

## Formalize in Cursor (this repo)

Run in **Cursor Agent** (workflow lives in `.cursor/skills/`, not in `.claude/`):

```text
/formalize-skill formalize_sdk_agents/examples/claude-verified-change-skill.md
```

Expected output beside the input: `claude-verified-change-skill-formalized.md`.

Structural golden (partial, no reference implementation block): [examples/claude-verified-change-skill-formalized.md](examples/claude-verified-change-skill-formalized.md).

### What changes when you formalize

| Before (Claude skill bullets) | After (formalized **K**) |
|------------------------------|---------------------------|
| Numbered instructions | States and **Δ** rows |
| “If tests pass” prose | Guard on `test_result` observation |
| “Repeat” | REPAIR loop with explicit **FAILURE** when bounded |
| YAML description | Provenance / **c₀** framing only |

Optional next step: `/synthesize-skill … --framework langchain|strands` — same as any skill formalized file ([SYNTHESIS_CONVERT_EXAMPLE.md](../synthesize_sdk_agents/SYNTHESIS_CONVERT_EXAMPLE.md)).

## Your own Claude projects

Point `/formalize-skill` at skills in **your** tree, for example:

```text
/formalize-skill path/to/your-repo/.claude/skills/my-skill/SKILL.md
```

Or copy skill markdown into the repo (as with the verified-change fixture) and formalize the copy. This project only hosts **examples** and **Cursor** workflow skills.

## Related

| Doc | Use |
|-----|-----|
| [SKILL_CONVERT_EXAMPLE.md](SKILL_CONVERT_EXAMPLE.md) | Cursor cookbook skills (`prove-it`, `dag-task-runner`) |
| [COMPONENTS.md](COMPONENTS.md) | Skill **K** inside worker **W** |
| [README.md](README.md) | Full how-to for formalize/synthesize |