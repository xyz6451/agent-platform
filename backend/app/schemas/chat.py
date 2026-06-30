from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)
    session_id: str | None = None


class ChatEvent(BaseModel):
    type: str  # thinking | calling_tool | observation | final_answer | error
    content: str | None = None
    tool_name: str | None = None
    tool_args: dict | None = None
    success: bool | None = None
    duration_ms: int | None = None
