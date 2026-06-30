from pydantic import BaseModel


class ToolInfo(BaseModel):
    name: str
    description: str
    parameters: dict | None = None
    is_builtin: bool = True


class CustomToolCreate(BaseModel):
    name: str
    description: str
    method: str = "GET"
    url_template: str
    headers: dict = {}
    parameters: dict = {}
