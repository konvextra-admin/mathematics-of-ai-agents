#!/usr/bin/env python3
"""beforeSubmitPrompt hook: inject Konvextra formalize/synthesize skill context."""

import json
import os
import re
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MAP_PATH = os.path.join(SCRIPT_DIR, "konvextra_commands.json")

SLASH_PATTERN = re.compile(
    r"(?:^|(?<=\s))(/formalize-(?:hook|skill|tool|mcp-server|agent)|"
    r"/synthesize-(?:hook|skill|tool|mcp-server|agent))(?=\s|$|[,;])",
    re.MULTILINE,
)
FRAMEWORK_PATTERN = re.compile(
    r"--framework\s+(langchain|strands|lc)\b",
    re.IGNORECASE,
)


def read_stdin_json():
    # Hooks send a single JSON object on stdin; tolerate empty input.
    raw = sys.stdin.read()
    if not raw.strip():
        return {}
    return json.loads(raw)


def load_command_map():
    # Central map links slash tokens to skill paths and pipeline checklists.
    with open(MAP_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def find_repo_root():
    # Walk upward from hook script to find directory containing konvextra map anchor.
    current = SCRIPT_DIR
    for _ in range(8):
        candidate = os.path.join(current, "formalize_sdk_agents", "COMMANDS.md")
        if os.path.isfile(candidate):
            return current
        parent = os.path.dirname(current)
        if parent == current:
            break
        current = parent
    return os.getcwd()


def detect_slash_command(prompt_text):
    # Pick the first recognized pipeline slash token in the user prompt.
    if not prompt_text:
        return None
    match = SLASH_PATTERN.search(prompt_text)
    if not match:
        return None
    return match.group(1)


def parse_framework_flag(prompt_text):
    # Synthesis stage requires an explicit framework flag (aliases: lc, langchain, strands).
    if not prompt_text:
        return None
    match = FRAMEWORK_PATTERN.search(prompt_text)
    if not match:
        return None
    value = match.group(1).lower()
    if value == "lc":
        return "langchain"
    return value


def build_injection_text(command_id, entry, catalog, repo_root):
    # Compose agent-facing checklist: skill path, outputs, and COMMANDS.md rules.
    skill_rel = entry.get("skill", "")
    skill_abs = os.path.join(repo_root, skill_rel.replace("/", os.sep))
    commands_rel = catalog.get("commands_md", "formalize_sdk_agents/COMMANDS.md")
    lines = [
        "[Konvextra pipeline hook]",
        "The user invoked `{}`. Treat this as binding; do not improvise a generic lint or refactor task.".format(
            command_id
        ),
        "",
        "1. Read and follow the project skill (complete file):",
        "   {}".format(skill_rel),
        "   Absolute: {}".format(skill_abs),
        "",
        "2. Canonical command table and I/O defaults:",
        "   {}".format(commands_rel),
        "",
        "3. Stage: {} | Component: {}".format(
            entry.get("stage"), entry.get("component")
        ),
        "4. Primary output(s): {}".format(entry.get("primary_output")),
        "5. Typical invocation: {}".format(entry.get("invoke_hint")),
        "",
        "Workflow (check off as you go):",
    ]
    for step in entry.get("workflow", []):
        lines.append("- [ ] {}".format(step))
    stage = entry.get("stage")
    if stage == "formalize":
        lines.extend(
            [
                "",
                "Formalize rules:",
                "- Write `<stem>-formalized.md` beside the primary input unless the user overrides the path.",
                "- Mandatory HiTL: ask user LangChain vs Strands before any reference implementation code in the formalized file.",
                "- Do not create git commits unless the user explicitly asks.",
            ]
        )
    if stage == "synthesize":
        framework = entry.get("_parsed_framework")
        lines.extend(
            [
                "",
                "Synthesize rules:",
                "- Input must be a `*-formalized.md` from the matching formalize skill.",
                "- Emit `<stem>-synthesized.py` and `<stem>-synthesis.md` (or `--out-dir` if given).",
                "- Code: no nested functions; no type hints on drivers; CoT step comments in functions.",
                "- Framework for this run: {}.".format(
                    framework if framework else "(missing — see block message)"
                ),
                "- Do not create git commits unless the user explicitly asks.",
            ]
        )
    lines.append("")
    lines.append(
        "If the formalized input is missing required sections, stop and route back to the matching `/formalize-*` command."
    )
    return "\n".join(lines)


def make_allow_response(context_text, agent_summary):
    # Documented fields: continue. Also send additional_context (session/postTool pattern) for injection.
    payload = {"continue": True, "additional_context": context_text}
    if agent_summary:
        payload["agent_message"] = agent_summary
    return payload


def make_block_response(user_message):
    return {"continue": False, "user_message": user_message}


def main():
    payload = read_stdin_json()
    prompt_text = payload.get("prompt") or payload.get("user_prompt") or ""
    command_id = detect_slash_command(prompt_text)
    if not command_id:
        print("{}")
        return

    catalog = load_command_map()
    commands = catalog.get("commands", {})
    entry = commands.get(command_id)
    if not entry:
        print("{}")
        return

    repo_root = find_repo_root()
    if entry.get("requires_framework"):
        framework = parse_framework_flag(prompt_text)
        if not framework:
            msg = (
                "{} requires `--framework langchain|strands` (aliases: lc). "
                "Add the flag and submit again.".format(command_id)
            )
            print(json.dumps(make_block_response(msg)))
            return
        entry = dict(entry)
        entry["_parsed_framework"] = framework

    context_text = build_injection_text(command_id, entry, catalog, repo_root)
    agent_summary = (
        "Konvextra {}: read {} and follow formalize_sdk_agents/COMMANDS.md outputs.".format(
            command_id, entry.get("skill", "")
        )
    )
    print(json.dumps(make_allow_response(context_text, agent_summary)))


if __name__ == "__main__":
    main()