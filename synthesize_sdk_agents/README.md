# synthesize_sdk_agents

**Commands (ten):** [formalize_sdk_agents/COMMANDS.md](../formalize_sdk_agents/COMMANDS.md) — `/synthesize-{component}` and `/synthesize-agent` with required `--framework`.

Turn **`*-formalized.md`** (from [formalize_sdk_agents](../formalize_sdk_agents/)) into framework-specific Python plus an integration manifest.

## Prerequisite

Run the matching `/formalize-{component}` skill first. Synthesis accepts only formalized markdown.

## Skills

| Skill | Invocation |
|-------|------------|
| [synthesize-skill](../.cursor/skills/synthesize-skill/SKILL.md) | `/synthesize-skill <formalized.md> --framework langchain\|strands [--out-dir]` |
| [synthesize-hook](../.cursor/skills/synthesize-hook/SKILL.md) | `/synthesize-hook <formalized.md> --framework ...` |
| [synthesize-tool](../.cursor/skills/synthesize-tool/SKILL.md) | `/synthesize-tool <formalized.md> --framework ...` |
| [synthesize-mcp-server](../.cursor/skills/synthesize-mcp-server/SKILL.md) | `/synthesize-mcp-server <formalized.md> --framework ...` |
| [synthesize-agent](../.cursor/skills/synthesize-agent/SKILL.md) | `/synthesize-agent <agent-formalized.md> --framework ...` |

Formalize counterpart for MCP server: [formalize-mcp-server](../.cursor/skills/formalize-mcp-server/SKILL.md).

**Framework aliases:** `langchain`, `lc`, `strands` (case-insensitive).

**Outputs (default beside input):** `<stem>-synthesized.py`, `<stem>-synthesis.md`.

## Reference

| File | Purpose |
|------|---------|
| [reference/agent-boundaries.md](reference/agent-boundaries.md) | Ingress/egress contracts per component |
| [reference/framework-patterns.md](reference/framework-patterns.md) | LangChain vs Strands patterns |
| [reference/output-template-synthesis.md](reference/output-template-synthesis.md) | `*-synthesis.md` layout |
| [SYNTHESIS_CONVERT_EXAMPLE.md](SYNTHESIS_CONVERT_EXAMPLE.md) | End-to-end skill example |

Overview: [COMPONENTS.md](../formalize_sdk_agents/COMPONENTS.md) (formalize + synthesize pipeline).

Future frameworks: document in issues/README only; current support is **langchain** and **strands**.

## Examples

| Formalized input | Synthesized outputs |
|------------------|---------------------|
| `formalize_sdk_agents/examples/sample-skill-formalized.md` | `examples/sample-skill-synthesized.py`, `sample-skill-synthesis.md` |
| `sample-hook-formalized.md` | `sample-hook-synthesized.py`, `sample-hook-synthesis.md` |
| `sample-tool-formalized.md` | `sample-tool-synthesized.py`, `sample-tool-synthesis.md` |
| `sample-mcp-formalized.md` | `sample-mcp-synthesized.py`, `sample-mcp-synthesis.md` |