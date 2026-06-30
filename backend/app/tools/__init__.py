from app.tools.base import BaseTool, ToolResult
from app.tools.web_search import WebSearchTool, WebFetchTool
from app.tools.sql_query import SQLTool
from app.tools.file_ops import FileTool
from app.tools.python_repl import PythonREPLTool
from app.tools.api_caller import APITool
from app.tools.knowledge_search import KnowledgeSearchTool

BUILTIN_TOOLS: dict[str, type[BaseTool]] = {
    "knowledge_search": KnowledgeSearchTool,
    "web_search": WebSearchTool,
    "web_fetch": WebFetchTool,
    "sql_query": SQLTool,
    "file_ops": FileTool,
    "python_repl": PythonREPLTool,
    "api_caller": APITool,
}


def create_tool(name: str, **kwargs) -> BaseTool:
    """Factory to create a tool instance by name."""
    tool_cls = BUILTIN_TOOLS.get(name)
    if tool_cls is None:
        raise ValueError(f"Unknown tool: {name}")
    return tool_cls(**kwargs)


__all__ = ["BaseTool", "ToolResult", "BUILTIN_TOOLS", "create_tool"]
