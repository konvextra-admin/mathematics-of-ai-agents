"""
read_document — synthesized tool T.

INGRESS: tool_core(path, env=None)
EGRESS: outcome dict {ok, text}
FRAMEWORK: langchain factory provided
PARENT: apply_tool_result updates W state from outcome only.
"""


def tool_core(path, env=None):
    # Pure T — no worker state mutation.
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        return {"ok": True, "text": text}
    except OSError:
        return {"ok": False, "text": None}


def apply_tool_result(state, c, outcome):
    # Egress into worker Δ — illustrate SUMMARIZE vs FAILURE branch.
    if outcome["ok"]:
        c["text"] = outcome["text"]
        return "SUMMARIZE", c
    return "FAILURE", c


def make_langchain_tool():
    from langchain_core.tools import StructuredTool
    return StructuredTool.from_function(
        func=tool_core,
        name="read_document",
        description="Read UTF-8 file; returns ok and text.",
    )