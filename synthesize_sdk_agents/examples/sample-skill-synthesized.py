"""
validate-and-summarize-doc — synthesized sub-skill K.

INGRESS: run_skill(initial_path, ask_user_for_path, run_extract)
EGRESS: (status, c) with status in SUCCESS, FAILURE
FRAMEWORK: langchain
PARENT: worker W branches on status; this module does not set parent state.
"""

import os
import subprocess

from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

DENIED = "DENIED"


class SummaryProposal(BaseModel):
    summary: str = Field(description="At most three sentences")


def run_extract_default(path):
    # EXTRACT transition: trusted script observation.
    result = subprocess.run(
        ["python", "scripts/extract_text.py", path],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return None
    return result.stdout


def valid_text(text):
    # VALIDATE guard from formalized transition table.
    return text is not None and len(text.strip()) >= 50


def propose_summary_lc(text):
    # SUMMARIZE DECIDE state — LangChain structured output only.
    model = ChatOpenAI(model=os.environ["OPENAI_MODEL"], timeout=30, max_retries=0)
    planner = model.with_structured_output(SummaryProposal, method="json_schema", strict=True)
    return planner.invoke(f"Summarize in at most three sentences:\n\n{text}")


def delta(state, c, event, ask_user_for_path, run_extract, propose_summary):
    # Central Δ — maps formalized transition rows to next state and context updates.
    next_state = state
    if state == "READ":
        next_state = "EXTRACT"
    elif state == "EXTRACT":
        c["text"] = run_extract(c["path"])
        next_state = "FAILURE" if c["text"] is None else "VALIDATE"
    elif state == "VALIDATE":
        if valid_text(c["text"]):
            c["validation_passed"] = True
            next_state = "SUMMARIZE"
        elif not c["alt_path_attempted"]:
            c["alt_path_attempted"] = True
            next_state = "AWAIT_ALT_PATH"
        else:
            next_state = "FAILURE"
    elif state == "AWAIT_ALT_PATH":
        c["path"] = ask_user_for_path()
        next_state = "EXTRACT"
    elif state == "SUMMARIZE":
        proposal = propose_summary(c["text"])
        c["summary"] = proposal.summary
        next_state = "SUCCESS"
    return next_state, c


def run_skill(initial_path, ask_user_for_path=None, run_extract=None, propose_summary=None):
    # Ingress for parent worker W.
    if ask_user_for_path is None:
        ask_user_for_path = lambda: initial_path
    if run_extract is None:
        run_extract = run_extract_default
    if propose_summary is None:
        propose_summary = propose_summary_lc

    state = "READ"
    c = {
        "path": initial_path,
        "text": None,
        "validation_passed": False,
        "alt_path_attempted": False,
        "summary": None,
    }

    while state not in ("SUCCESS", "FAILURE"):
        state, c = delta(state, c, None, ask_user_for_path, run_extract, propose_summary)

    return state, c