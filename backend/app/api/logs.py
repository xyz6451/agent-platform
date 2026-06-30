from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.models.execution_log import ExecutionLog

router = APIRouter(prefix="/api/logs", tags=["logs"])


@router.get("")
async def list_logs(
    tool_name: str | None = None,
    success: bool | None = None,
    limit: int = Query(default=50, le=200),
    db: AsyncSession = Depends(get_db),
):
    query = select(ExecutionLog).order_by(ExecutionLog.created_at.desc()).limit(limit)
    if tool_name:
        query = query.where(ExecutionLog.tool_name == tool_name)
    if success is not None:
        query = query.where(ExecutionLog.success == success)

    result = await db.execute(query)
    logs = result.scalars().all()
    return [
        {
            "id": log.id,
            "message_id": log.message_id,
            "tool_name": log.tool_name,
            "input_args": log.input_args,
            "output_result": log.output_result,
            "success": log.success,
            "duration_ms": log.duration_ms,
            "created_at": log.created_at.isoformat(),
        }
        for log in logs
    ]
