class MCPManager:

    def __init__(self):
        self.tools = {}

    def register(self, name, tool):
        self.tools[name] = tool

    def list_tools(self):
        return list(self.tools.keys())

    def execute(self, name, *args, **kwargs):

        if name not in self.tools:
            raise Exception(f"MCP tool '{name}' not found.")

        return self.tools[name](*args, **kwargs)


mcp = MCPManager()
