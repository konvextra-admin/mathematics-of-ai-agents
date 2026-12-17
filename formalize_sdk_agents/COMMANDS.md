# Formalize and synthesize commands

There is **no** umbrella `/formalize` command. Always use a **component-specific** hyphen command below.

## End-to-end pipeline

**Components**

```text
source artifact
  → /formalize-{component} …
  → <stem>-formalized.md
  → /synthesize-{component} <stem>-formalized.md --framework langchain|strands [--out-dir]
  → <stem>-synthesized.py + <stem>-synthesis.md
```

**Agent assembly** (directory and/or explicit files)

```text
agent tree (+ optional bootstrap via component commands above)
  → /formalize-agent --root … [--files …] [--framework …]
  → <stem>-agent-formalized.md
  → /synthesize-agent <stem>-agent-formalized.md --framework langchain|strands [--out-dir]
  → <stem>-agent-synthesized.py + <stem>-agent-synthesis.md
```

Component tokens: `hook`, `mcp-server`, `skill`, `tool`. Agent tier: `agent`.

Overview: [COMPONENTS.md](COMPONENTS.md) · Formalize assets: [README.md](README.md) · Synthesis: [synthesize_sdk_agents/README.md](../synthesize_sdk_agents/README.md).

---

## All ten commands

| Command | Project skill | Primary input | Primary output |
|---------|-----------------|---------------|----------------|
| `/formalize-hook` | [.cursor/skills/formalize-hook/SKILL.md](../.cursor/skills/formalize-hook/SKILL.md) | `hooks.json` and referenced hook script | `<stem>-formalized.md` |
| `/formalize-mcp-server` | [.cursor/skills/formalize-mcp-server/SKILL.md](../.cursor/skills/formalize-mcp-server/SKILL.md) | MCP server README or `mcp.json` (+ tool list) | `<stem>-formalized.md` |
| `/formalize-skill` | [.cursor/skills/formalize-skill/SKILL.md](../.cursor/skills/formalize-skill/SKILL.md) | `SKILL.md` or skill markdown | `<stem>-formalized.md` |
| `/formalize-tool` | [.cursor/skills/formalize-tool/SKILL.md](../.cursor/skills/formalize-tool/SKILL.md) | Tool markdown or `.py` | `<stem>-formalized.md` |
| `/synthesize-hook` | [.cursor/skills/synthesize-hook/SKILL.md](../.cursor/skills/synthesize-hook/SKILL.md) | `*-formalized.md` (hook) | `*-synthesized.py`, `*-synthesis.md` |
| `/synthesize-mcp-server` | [.cursor/skills/synthesize-mcp-server/SKILL.md](../.cursor/skills/synthesize-mcp-server/SKILL.md) | `*-formalized.md` (MCP server) | `*-synthesized.py`, `*-synthesis.md` |
| `/synthesize-skill` | [.cursor/skills/synthesize-skill/SKILL.md](../.cursor/skills/synthesize-skill/SKILL.md) | `*-formalized.md` (skill) | `*-synthesized.py`, `*-synthesis.md` |
| `/synthesize-tool` | [.cursor/skills/synthesize-tool/SKILL.md](../.cursor/skills/synthesize-tool/SKILL.md) | `*-formalized.md` (tool) | `*-synthesized.py`, `*-synthesis.md` |
| `/formalize-agent` | [.cursor/skills/formalize-agent/SKILL.md](../.cursor/skills/formalize-agent/SKILL.md) | Directory (`--root`) and/or `--files` | `<stem>-agent-formalized.md` |
| `/synthesize-agent` | [.cursor/skills/synthesize-agent/SKILL.md](../.cursor/skills/synthesize-agent/SKILL.md) | `*-agent-formalized.md` | `*-agent-synthesized.py`, `*-agent-synthesis.md` |

---

## Invocation shapes

| Command | Typical invocation |
|---------|-------------------|
| `/formalize-hook` | `/formalize-hook path/to/hooks.json` or script path with optional `--hooks` |
| `/formalize-mcp-server` | `/formalize-mcp-server path/to/mcp.json` or `server.md` [optional-output.md] |
| `/formalize-skill` | `/formalize-skill path/to/SKILL.md` [optional-output.md] |
| `/formalize-tool` | `/formalize-tool path/to/tool.md` or `.py` |
| `/synthesize-hook` | `/synthesize-hook path/to/stem-formalized.md --framework langchain\|strands` [--out-dir] |
| `/synthesize-mcp-server` | `/synthesize-mcp-server path/to/stem-formalized.md --framework langchain\|strands` [--out-dir] |
| `/synthesize-skill` | `/synthesize-skill path/to/stem-formalized.md --framework langchain\|strands` [--out-dir] |
| `/synthesize-tool` | `/synthesize-tool path/to/stem-formalized.md --framework langchain\|strands` [--out-dir] |
| `/formalize-agent` | `/formalize-agent --root path/to/dir` [--files a,b] [--kind worker\|orchestrator\|hybrid] [--framework langchain\|strands] [--skip-bootstrap] |
| `/synthesize-agent` | `/synthesize-agent path/to/stem-agent-formalized.md --framework langchain\|strands` [--out-dir] |

**Framework aliases:** `langchain`, `lc`, `strands` (case-insensitive). Synthesis **requires** `--framework` (no HiTL gate).

Formalize skills that sit on worker **proposal** paths use a mandatory HiTL LangChain vs Strands choice **before** reference implementation code in the `*-formalized.md` ([AI_AGENT_HARNESS.md](../AI_AGENT_HARNESS.md) §5).

---

## Outputs (defaults)

| Stage | Files | Location |
|-------|-------|----------|
| Formalize | `<stem>-formalized.md` | Beside primary input unless overridden |
| Formalize agent | `<stem>-agent-formalized.md` | Beside `--root` or first `--files` path unless `--out` |
| Synthesize | `<stem>-synthesized.py`, `<stem>-synthesis.md` | Beside formalized file, or `--out-dir` |
| Synthesize agent | `<stem>-agent-synthesized.py`, `<stem>-agent-synthesis.md` | Beside agent formalized file, or `--out-dir` |

`/formalize-agent` requires `--framework` when **bootstrap** runs component `/synthesize-*` steps.

---

## Related docs by component

| Component | Formalize guide | Synthesis example |
|-----------|-----------------|-------------------|
| Skill | [SKILL_CONVERT_EXAMPLE.md](SKILL_CONVERT_EXAMPLE.md) | [SYNTHESIS_CONVERT_EXAMPLE.md](../synthesize_sdk_agents/SYNTHESIS_CONVERT_EXAMPLE.md) |
| Hook | [HOOK_CONVERT_EXAMPLE.md](HOOK_CONVERT_EXAMPLE.md) | [SYNTHESIS_CONVERT_EXAMPLE.md](../synthesize_sdk_agents/SYNTHESIS_CONVERT_EXAMPLE.md) |
| Tool | [TOOL_CONVERT_EXAMPLE.md](TOOL_CONVERT_EXAMPLE.md) | [SYNTHESIS_CONVERT_EXAMPLE.md](../synthesize_sdk_agents/SYNTHESIS_CONVERT_EXAMPLE.md) |
| MCP server | [MCP_CONVERT_EXAMPLE.md](MCP_CONVERT_EXAMPLE.md) | [SYNTHESIS_CONVERT_EXAMPLE.md](../synthesize_sdk_agents/SYNTHESIS_CONVERT_EXAMPLE.md) |
| Agent | [AGENT_CONVERT_EXAMPLE.md](AGENT_CONVERT_EXAMPLE.md) | [sample-agent-agent-synthesis.md](../synthesize_sdk_agents/examples/sample-agent-agent-synthesis.md) |

---

## Cursor project hooks

Typing any slash command above (ten commands) in **Agent** chat triggers [`.cursor/hooks.json`](../.cursor/hooks.json) (`beforeSubmitPrompt`) to inject the matching skill path, output naming (`*-formalized.md` / `*-synthesized.py` + `*-synthesis.md`), and checklist from [COMMANDS.md](COMMANDS.md). Details, wiring table, and CLI tests: [HOOKS.md](HOOKS.md).