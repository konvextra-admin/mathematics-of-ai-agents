"""
sample-agent — synthesized hybrid orchestrator + vertex workers.

INGRESS: run_orchestrator(spec, deps=None)
EGRESS: dict with status, vertex_status, c
FRAMEWORK: langchain
KIND: hybrid
REGISTRY: see sample-agent-agent-synthesis.md
"""

import importlib.util
import json
import os

F_FAILURE = "FAILURE"
F_SUCCESS = "SUCCESS"


def load_module_from_path(module_name, file_path):
    # Load registry synthesized module by absolute path from manifest.
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build_registry(repo_root):
    # Paths align with sample-agent-agent-formalized.md component registry.
    synth_dir = os.path.join(repo_root, "synthesize_sdk_agents", "examples")
    tree_tools = os.path.join(
        repo_root,
        "formalize_sdk_agents",
        "examples",
        "sample-agent-tree",
        "tools",
        "path_check.py",
    )
    reg = {}
    skill_path = os.path.join(synth_dir, "sample-skill-synthesized.py")
    if os.path.isfile(skill_path):
        reg["K1"] = load_module_from_path("sample_skill_k1", skill_path)
    if os.path.isfile(tree_tools):
        reg["T1"] = load_module_from_path("path_check_t1", tree_tools)
    return reg


def run_vertex_research(c, registry):
    # VERTEX: research | G | registry T1, optional K1
    # STATE: INIT | Δ row 1
    path = c.get("path", "")
    # STATE: CHECK_PATH | Δ row 2
    t1 = registry.get("T1")
    if t1 is None:
        return F_FAILURE, c
    outcome = t1.tool_core({"path": path})
    if not outcome.get("ok"):
        # STATE: FAILURE | Δ row 3
        return F_FAILURE, c
    c["tool_outcome"] = outcome
    k1 = registry.get("K1")
    if k1 is not None:
        # STATE: INVOKE_K | Δ row 4
        status, k_ctx = k1.run_skill(path)
        c.update(k_ctx)
        if status != F_SUCCESS:
            # STATE: FAILURE | Δ row 5
            return F_FAILURE, c
    c["research_done"] = True
    return F_SUCCESS, c


def run_vertex_summarize(c):
    # VERTEX: summarize | G
    # STATE: VERIFY | Δ row 1
    if c.get("research_done"):
        c["summary"] = "ok"
        return F_SUCCESS, c
    # STATE: FAILURE | Δ row 2
    return F_FAILURE, c


def run_orchestrator(spec, deps=None):
    # INGRESS: orchestrator macro G over tasks.json order (research -> summarize).
    repo_root = spec.get("repo_root") or os.getcwd()
    registry = build_registry(repo_root)
    c = {"path": spec.get("path", "")}
    vertex_status = {}
    status, c = run_vertex_research(c, registry)
    vertex_status["research"] = status
    if status != F_SUCCESS:
        return {"status": F_FAILURE, "vertex_status": vertex_status, "c": c}
    status, c = run_vertex_summarize(c)
    vertex_status["summarize"] = status
    final = F_SUCCESS if status == F_SUCCESS else F_FAILURE
    return {"status": final, "vertex_status": vertex_status, "c": c}


def load_tasks_json(repo_root):
    path = os.path.join(
        repo_root,
        "formalize_sdk_agents",
        "examples",
        "sample-agent-tree",
        "tasks.json",
    )
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)