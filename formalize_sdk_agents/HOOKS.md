# Konvextra pipeline Cursor hooks

Project hooks wire the ten **formalize / synthesize** slash commands (eight components + agent tier) to the matching [`.cursor/skills/`](../.cursor/skills/) implementations. Command reference: [COMMANDS.md](COMMANDS.md).

## Layout

| File | Role |
|------|------|
| [`.cursor/hooks.json`](../.cursor/hooks.json) | Registers `beforeSubmitPrompt` → injection script |
| [`.cursor/hooks/konvextra-slash-command.py`](../.cursor/hooks/konvextra-slash-command.py) | Detects slash commands in the user prompt; returns context JSON |
| [`.cursor/hooks/konvextra_commands.json`](../.cursor/hooks/konvextra_commands.json) | Map: slash token → skill path, stage, outputs, checklist |

Walkthrough for hook formalization (separate topic): [HOOK_CONVERT_EXAMPLE.md](HOOK_CONVERT_EXAMPLE.md).

## How each command is wired

All ten commands share **one** `beforeSubmitPrompt` hook entry. The script matches the prompt text and loads the row for that token from `konvextra_commands.json`. There is no per-command `hooks.json` entry because Cursor’s `beforeSubmitPrompt` matcher is always `UserPromptSubmit` (it does not filter on prompt body).

| Slash command | Skill injected |
|---------------|----------------|
| `/formalize-hook` | `.cursor/skills/formalize-hook/SKILL.md` |
| `/formalize-skill` | `.cursor/skills/formalize-skill/SKILL.md` |
| `/formalize-tool` | `.cursor/skills/formalize-tool/SKILL.md` |
| `/formalize-mcp-server` | `.cursor/skills/formalize-mcp-server/SKILL.md` |
| `/synthesize-hook` | `.cursor/skills/synthesize-hook/SKILL.md` |
| `/synthesize-skill` | `.cursor/skills/synthesize-skill/SKILL.md` |
| `/synthesize-tool` | `.cursor/skills/synthesize-tool/SKILL.md` |
| `/synthesize-mcp-server` | `.cursor/skills/synthesize-mcp-server/SKILL.md` |
| `/formalize-agent` | `.cursor/skills/formalize-agent/SKILL.md` |
| `/synthesize-agent` | `.cursor/skills/synthesize-agent/SKILL.md` |

**Synthesize** commands (including `/synthesize-agent`) without `--framework langchain|strands|lc` are **blocked** (`continue: false`) with a short `user_message`.

## Event and intervention (Konvextra view)

| Field | Value |
|-------|--------|
| Cursor event | `beforeSubmitPrompt` |
| Matcher | `UserPromptSubmit` (host constant; not regex on prompt text) |
| Guard `g` | Prompt contains one of the ten slash tokens |
| Intervention `I` | Inject skill path, `COMMANDS.md` rules, workflow checklist |
| Fail policy | Fail-open when no token matches (empty JSON `{}`) |

## Local testing (stdin JSON)

From the repository root, pipe hook input on stdin. Use `python` on Windows; use `python3` on Unix if preferred.

**Formalize example**

```powershell
@'
{"prompt":"/formalize-hook formalize_sdk_agents/examples/sample-hook.json"}
'@ | python .cursor/hooks/konvextra-slash-command.py
```

Expect JSON with `"continue": true` and a long `"additional_context"` string referencing `formalize-hook/SKILL.md`.

**Synthesize example (with framework)**

```powershell
@'
{"prompt":"/synthesize-hook formalize_sdk_agents/examples/sample-hook-formalized.md --framework langchain"}
'@ | python .cursor/hooks/konvextra-slash-command.py
```

**Synthesize without framework (blocked)**

```powershell
@'
{"prompt":"/synthesize-hook formalize_sdk_agents/examples/sample-hook-formalized.md"}
'@ | python .cursor/hooks/konvextra-slash-command.py
```

Expect `"continue": false` and a `user_message` about `--framework`.

In Cursor, enable project hooks, submit a real agent prompt containing a slash command, and inspect the **Hooks** output channel if behavior differs from CLI tests.

## Matcher limitations

- **`beforeSubmitPrompt` matchers** do not receive the user’s text. The only documented matcher value is `UserPromptSubmit`, so **slash-command filtering must live in the hook script** (this repo’s `SLASH_PATTERN` in `konvextra-slash-command.py`).
- Matchers on other events use **JavaScript-style** regex (not POSIX). That does not help for prompt-body detection on `beforeSubmitPrompt`.
- Official [Cursor hook docs](https://cursor.com/docs/agent/hooks) list `beforeSubmitPrompt` output as `continue` and `user_message` only. This hook also sets `additional_context` and `agent_message` (used on other events for context injection). If your Cursor build ignores those fields on `beforeSubmitPrompt`, rely on attaching the skill manually or watch for host updates; CLI tests still validate detection and checklist text.