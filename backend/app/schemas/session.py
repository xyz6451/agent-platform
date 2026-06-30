from datetime import datetime
from pydantic import BaseModel


class SessionCreate(BaseModel):
    agent_id: str
    title: str = "New Chat"


class SessionResponse(BaseModel):
    id: str
    agent_id: str
    title: str
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class SessionListResponse(BaseModel):
    sessions: list[SessionResponse]
    total: int


class MessageResponse(BaseModel):
    id: str
    session_id: str
    role: str
    content: str
    tool_calls: dict | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
