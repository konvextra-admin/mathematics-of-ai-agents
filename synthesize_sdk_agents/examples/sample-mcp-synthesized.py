"""
example-db MCP client gateway.

INGRESS: configure(task_scope), dispatch(name, arguments)
EGRESS: observation dict or DENIED
FRAMEWORK: plain Python gateway
"""

DENIED = "DENIED"


class McpClientGateway:
    def __init__(self, call_tool_fn):
        self._call_tool = call_tool_fn
        self.allowed_record = None

    def configure(self, task_scope):
        # Bind trusted record id from task scope.
        self.allowed_record = task_scope.get("record_id", "record-42")

    def list_exposed_tools(self):
        # Exposure ⊆ Cap(M) — model sees only read_record.
        return ["read_record"]

    def permitted_call(self, name, arguments):
        return (
            name == "read_record"
            and arguments == {"record_id": self.allowed_record}
        )

    def dispatch(self, name, arguments):
        if not self.permitted_call(name, arguments):
            return DENIED
        return self._call_tool(name, arguments)