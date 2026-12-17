"""
Sample hybrid agent driver (instructional).

Macro: load tasks.json DAG, run each vertex worker loop.
Vertex research: tool path_check then sub-skill validation.
Vertex summarize: placeholder SUCCESS (no LLM in sample).
"""

import json
import os
import sys

_TREE = os.path.dirname(os.path.abspath(__file__))
if _TREE not in sys.path:
    sys.path.insert(0, _TREE)
from tools.path_check import tool_core


def load_tasks(path):
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    return data.get("tasks", [])


def run_vertex_research(c, repo_root):
    # Worker W for vertex research: CHECK_PATH then INVOKE_K stub.
    path = c.get("path", "")
    outcome = tool_core({"path": path})
    if not outcome.get("ok"):
        return "FAILURE", c
    c["research_done"] = True
    return "SUCCESS", c


def run_vertex_summarize(c):
    if not c.get("research_done"):
        return "FAILURE", c
    c["summary"] = "ok"
    return "SUCCESS", c


def run_driver(task_path, tasks_json):
    c = {"path": task_path}
    order = ["research", "summarize"]
    for vertex in order:
        if vertex == "research":
            status, c = run_vertex_research(c, os.getcwd())
        else:
            status, c = run_vertex_summarize(c)
        if status != "SUCCESS":
            return status, c
    return "SUCCESS", c


if __name__ == "__main__":
  import sys

  p = sys.argv[1] if len(sys.argv) > 1 else __file__
  print(run_driver(p, os.path.join(os.path.dirname(__file__), "tasks.json")))