from fastapi import APIRouter
from app.tools import BUILTIN_TOOLS, create_tool
from app.schemas.tool import ToolInfo

router = APIRouter(prefix="/api/tools", tags=["tools"])


@router.get("", response_model=list[ToolInfo])
async def list_tools():
    tools = []
    for name, cls in BUILTIN_TOOLS.items():
        tool = create_tool(name)
        tools.append(ToolInfo(
            name=tool.name,
            description=tool.description,
            parameters=tool.parameters,
            is_builtin=True,
        ))
    return tools
