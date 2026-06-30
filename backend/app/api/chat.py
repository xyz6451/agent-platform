import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sse_starlette.sse import EventSourceResponse

from app.db.database import get_db, async_session
from app.models.agent import Agent
from app.models.session import Session
from app.models.message import Message
from app.models.execution_log import ExecutionLog
from app.schemas.chat import ChatRequest
from app.core.llm_gateway import LLMGateway
from app.core.agent_loop import ReActLoop
from app.core.tool_registry import ToolRegistry
from app.tools import create_tool

router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/agents/{agent_id}/chat")
async def chat_with_agent(agent_id: str, req: ChatRequest, db: AsyncSession = Depends(get_db)):
    # Load agent
    result = await db.execute(select(Agent).where(Agent.id == agent_id))
    agent = result.scalar_one_or_none()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    # Get or create session
    if req.session_id:
        result = await db.execute(select(Session).where(Session.id == req.session_id))
        session = result.scalar_one_or_none()
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
    else:
        session = Session(agent_id=agent_id, title=req.message[:100])
        db.add(session)
        await db.commit()
        await db.refresh(session)

    # Save user message
    user_msg = Message(session_id=session.id, role="user", content=req.message)
    db.add(user_msg)
    await db.commit()

    # Load context (last 20 messages)
    result = await db.execute(
        select(Message)
        .where(Message.session_id == session.id)
        .order_by(Message.created_at)
        .limit(20)
    )
    context_msgs = result.scalars().all()
    context = [{"role": m.role, "content": m.content} for m in context_msgs[:-1]]

    # Build tool registry
    registry = ToolRegistry()
    for tool_id in agent.tool_ids:
        if tool_id == "knowledge_search":
            tool = create_tool(tool_id, agent_id=agent_id)
        else:
            tool = create_tool(tool_id)
        registry.register(tool)

    # Build LLM provider
    llm = LLMGateway.create(agent.llm_provider, agent.llm_model)

    # Build ReAct loop
    loop = ReActLoop(llm=llm, registry=registry, max_iterations=agent.max_iterations)

    session_id = session.id

    async def event_stream():
        assistant_content = ""
        execution_logs = []

        async for step in loop.run(req.message, agent.system_prompt, context):
            event_data = {
                "type": step.type,
                "content": step.content,
                "tool_name": step.tool_name,
                "tool_args": step.tool_args,
            }
            if step.tool_result:
                event_data["success"] = step.tool_result.success
                log = ExecutionLog(
                    message_id="",
                    tool_name=step.tool_name or "",
                    input_args=step.tool_args or {},
                    output_result={"data": step.tool_result.data, "error": step.tool_result.error},
                    success=step.tool_result.success,
                    duration_ms=step.tool_result.data.get("duration_ms", 0) if step.tool_result.success else 0,
                )
                execution_logs.append(log)

            if step.type == "final_answer":
                assistant_content = step.content or ""

            yield {"event": "step", "data": json.dumps(event_data, ensure_ascii=False)}

        # Use a fresh DB session for writes (the outer session may already be closed)
        async with async_session() as write_db:
            asst_msg = Message(
                session_id=session_id,
                role="assistant",
                content=assistant_content,
            )
            write_db.add(asst_msg)
            await write_db.flush()

            for log in execution_logs:
                log.message_id = asst_msg.id
                write_db.add(log)

            # Update session title
            result = await write_db.execute(select(Session).where(Session.id == session_id))
            s = result.scalar_one_or_none()
            if s:
                if s.title in ("New Chat", req.message[:100]):
                    s.title = req.message[:100]
            await write_db.commit()

        yield {"event": "done", "data": json.dumps({"type": "done", "session_id": session_id})}

    return EventSourceResponse(event_stream())
