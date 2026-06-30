from datetime import datetime
from pydantic import BaseModel, Field


class AgentCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: str = ""
    system_prompt: str = "You are a helpful AI assistant."
    tool_ids: list[str] = Field(default_factory=list)
    llm_provider: str = "claude"
    llm_model: str = "claude-sonnet-4-6"
    max_iterations: int = 15


class AgentUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    system_prompt: str | None = None
    tool_ids: list[str] | None = None
    llm_provider: str | None = None
    llm_model: str | None = None
    max_iterations: int | None = None


class AgentResponse(BaseModel):
    id: str
    name: str
    description: str
    system_prompt: str
    tool_ids: list[str]
    llm_provider: str
    llm_model: str
    max_iterations: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class AgentListResponse(BaseModel):
    agents: list[AgentResponse]
    total: int
