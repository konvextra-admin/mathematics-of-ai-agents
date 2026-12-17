"""
Naive research agent — Konvextra-shaped LangChain worker W.

INGRESS: run_agent(workspace_root=None, question_path=None, report_path=None, deps=None)
EGRESS: (status, c) with status in SUCCESS, FAILURE
DECIDE states use LangChain structured output when OPENAI_API_KEY is set; else stub proposals.
"""

import os
import sys

_TREE = os.path.dirname(os.path.abspath(__file__))
if _TREE not in sys.path:
    sys.path.insert(0, _TREE)

from tools.read_workspace import tool_core as read_workspace_core
from tools.write_report import tool_core as write_report_core

from pydantic import BaseModel, Field

TERMINALS = ("SUCCESS", "FAILURE")
DEFAULT_MAX_REVISIONS = 2


class ReadPlanProposalModel(BaseModel):
    paths: list = Field(description="Note file paths relative to workspace")


class DraftProposal(BaseModel):
    markdown: str = Field(description="Full report body in markdown")


class CritiqueProposal(BaseModel):
    satisfied: bool = Field(description="True when report adequately answers the question")
    feedback: str = Field(description="Revision guidance when not satisfied")


class RevisionProposal(BaseModel):
    markdown: str = Field(description="Revised report body")


def load_question_text(workspace_root, question_path):
    # INIT: load research question from fixture file.
    full = os.path.join(workspace_root, question_path)
    with open(full, encoding="utf-8") as handle:
        return handle.read()


def build_snippet_block(snippets):
    parts = []
    for item in snippets:
        parts.append("## " + item["path"] + "\n\n" + item["text"])
    return "\n\n".join(parts)


def use_live_llm():
    return bool(os.environ.get("OPENAI_API_KEY"))


def propose_reads_lc(question, notes_hint):
    from langchain_openai import ChatOpenAI

    model = ChatOpenAI(model=os.environ["OPENAI_MODEL"], timeout=60, max_retries=0)
    planner = model.with_structured_output(ReadPlanProposalModel, method="json_schema", strict=True)
    prompt = (
        "Pick note files to read for this research question. "
        "Return paths only under data/notes/.\n\nQuestion:\n"
        + question
        + "\n\nHint list: data/notes/konvextra_worker.md, data/notes/langchain_loop.md"
    )
    out = planner.invoke(prompt)
    return out.paths


def propose_reads_stub(workspace_root):
    return ["data/notes/konvextra_worker.md", "data/notes/langchain_loop.md"]


def propose_draft_lc(question, snippet_block):
    from langchain_openai import ChatOpenAI

    model = ChatOpenAI(model=os.environ["OPENAI_MODEL"], timeout=90, max_retries=0)
    planner = model.with_structured_output(DraftProposal, method="json_schema", strict=True)
    prompt = (
        "Write a short markdown report answering the question using only the notes.\n\n"
        "Question:\n"
        + question
        + "\n\nNotes:\n"
        + snippet_block
    )
    out = planner.invoke(prompt)
    return out.markdown


def propose_draft_stub(question, snippet_block):
    return (
        "# Research report\n\n"
        "## Question\n\n"
        + question.strip()
        + "\n\n## Findings\n\n"
        "Konvextra workers separate proposals (DECIDE) from trusted Δ transitions; "
        "minimal LangChain agent loops can stop without verifying goals.\n\n"
        "## Sources\n\n"
        + snippet_block[:400]
        + "\n"
    )


def propose_critique_lc(question, report_body):
    from langchain_openai import ChatOpenAI

    model = ChatOpenAI(model=os.environ["OPENAI_MODEL"], timeout=60, max_retries=0)
    planner = model.with_structured_output(CritiqueProposal, method="json_schema", strict=True)
    prompt = (
        "Review the report against the question. Set satisfied=true only if both "
        "Konvextra worker shape and LangChain loop risks are addressed.\n\n"
        "Question:\n"
        + question
        + "\n\nReport:\n"
        + report_body
    )
    out = planner.invoke(prompt)
    return out.satisfied, out.feedback


def propose_critique_stub(report_body, revision_attempts):
    # After one revision pass, accept; first pass may request more detail.
    if revision_attempts >= 1 or "LangChain" in report_body and "Δ" in report_body:
        return True, ""
    return False, "Mention explicit Δ and Terminated vs goal satisfied."


def propose_revision_lc(question, report_body, feedback):
    from langchain_openai import ChatOpenAI

    model = ChatOpenAI(model=os.environ["OPENAI_MODEL"], timeout=90, max_retries=0)
    planner = model.with_structured_output(RevisionProposal, method="json_schema", strict=True)
    prompt = (
        "Revise the report using the feedback.\n\nQuestion:\n"
        + question
        + "\n\nFeedback:\n"
        + feedback
        + "\n\nCurrent report:\n"
        + report_body
    )
    out = planner.invoke(prompt)
    return out.markdown


def propose_revision_stub(report_body, feedback):
    extra = "\n\n## Revision note\n\nAddressed feedback: " + feedback + "\n"
    if "Δ" not in report_body:
        report_body = report_body.replace("## Findings", "## Findings\n\nExplicit Δ governs control flow.")
    return report_body + extra


def delta(state, c, deps):
    # Central Δ — mirrors formalized transition table rows.
    workspace = c["workspace_root"]
    env = {"workspace_root": workspace}
    next_state = state

    if state == "INIT":
        c["question"] = load_question_text(workspace, c["question_path"])
        next_state = "PLAN_READ"

    elif state == "PLAN_READ":
        if use_live_llm():
            c["read_paths"] = propose_reads_lc(c["question"], None)
        else:
            c["read_paths"] = propose_reads_stub(workspace)
        next_state = "READ_NOTES"

    elif state == "READ_NOTES":
        outcome = read_workspace_core({"paths": c["read_paths"]}, env)
        c["read_outcome"] = outcome
        if not outcome.get("ok"):
            next_state = "FAILURE"
        else:
            c["snippet_block"] = build_snippet_block(outcome["snippets"])
            next_state = "DRAFT"

    elif state == "DRAFT":
        if use_live_llm():
            c["report_body"] = propose_draft_lc(c["question"], c["snippet_block"])
        else:
            c["report_body"] = propose_draft_stub(c["question"], c["snippet_block"])
        next_state = "WRITE_REPORT"

    elif state == "WRITE_REPORT":
        outcome = write_report_core(
            {"path": c["report_path"], "body": c["report_body"]},
            env,
        )
        c["write_outcome"] = outcome
        if not outcome.get("ok"):
            next_state = "FAILURE"
        else:
            next_state = "CRITIQUE"

    elif state == "CRITIQUE":
        if use_live_llm():
            satisfied, feedback = propose_critique_lc(c["question"], c["report_body"])
        else:
            satisfied, feedback = propose_critique_stub(
                c["report_body"], c["revision_attempts"]
            )
        c["critique_satisfied"] = satisfied
        c["critique_feedback"] = feedback
        if satisfied:
            next_state = "SUCCESS"
        elif c["revision_attempts"] >= c["max_revisions"]:
            next_state = "FAILURE"
        else:
            next_state = "REVISE"

    elif state == "REVISE":
        c["revision_attempts"] = c["revision_attempts"] + 1
        if use_live_llm():
            c["report_body"] = propose_revision_lc(
                c["question"], c["report_body"], c["critique_feedback"]
            )
        else:
            c["report_body"] = propose_revision_stub(
                c["report_body"], c["critique_feedback"]
            )
        next_state = "WRITE_REPORT"

    return next_state, c


def run_agent(workspace_root=None, question_path=None, report_path=None, deps=None):
    # Ingress: run worker until terminal state.
    root = workspace_root or _TREE
    state = "INIT"
    c = {
        "workspace_root": root,
        "question_path": question_path or "data/question.md",
        "report_path": report_path or "output/report.md",
        "question": None,
        "read_paths": [],
        "snippet_block": "",
        "report_body": "",
        "revision_attempts": 0,
        "max_revisions": DEFAULT_MAX_REVISIONS,
        "critique_satisfied": False,
        "critique_feedback": "",
    }
    while state not in TERMINALS:
        state, c = delta(state, c, deps)
    return state, c


if __name__ == "__main__":
    status, ctx = run_agent()
    print("status:", status)
    print("report:", ctx.get("report_path"))
    print("revisions:", ctx.get("revision_attempts"))