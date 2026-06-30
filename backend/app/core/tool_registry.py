import asyncio
import time
from app.tools.base import BaseTool, ToolResult
from app.config import settings


class ToolRegistry:
    def __init__(self):
        self._tools: dict[str, BaseTool] = {}

    def register(self, tool: BaseTool):
        self._tools[tool.name] = tool

    def get(self, name: str) -> BaseTool | None:
        return self._tools.get(name)

    def list_tools(self) -> list[str]:
        return list(self._tools.keys())

    def get_tool_info(self) -> list[dict]:
        return [
            {"name": t.name, "description": t.description}
            for t in self._tools.values()
        ]

    def to_schemas(self) -> list[dict]:
        return [tool.to_openai_schema() for tool in self._tools.values()]

    async def execute(self, name: str, args: dict) -> ToolResult:
        tool = self.get(name)
        if tool is None:
            return ToolResult(success=False, error=f"Tool not found: {name}")

        start = time.perf_counter()
        try:
            result = await asyncio.wait_for(
                tool.execute(**args),
                timeout=settings.tool_timeout_seconds,
            )
            elapsed_ms = int((time.perf_counter() - start) * 1000)
            return ToolResult(success=True, data={"result": result, "duration_ms": elapsed_ms})
        except asyncio.TimeoutError:
            return ToolResult(success=False, error=f"Tool execution timed out after {settings.tool_timeout_seconds}s")
        except Exception as e:
            return ToolResult(success=False, error=str(e))
