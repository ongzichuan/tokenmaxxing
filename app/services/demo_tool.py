from app.services.mcp_service import mcp


def hello():

    return "Hello from MCP!"


mcp.register(
    "hello",
    hello
)
