import os
from pydantic_settings import BaseSettings


def _in_docker() -> bool:
    return os.path.exists("/.dockerenv") or os.path.isdir("/app/data")


class Settings(BaseSettings):
    # LLM
    anthropic_api_key: str = ""
    openai_api_key: str = ""
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    ollama_base_url: str = "http://localhost:11434"

    # Database (auto-detect Docker vs local)
    database_url: str = ""

    # Server
    host: str = "0.0.0.0"
    port: int = 8000

    # Agent defaults
    default_max_iterations: int = 15
    tool_timeout_seconds: int = 30

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()

# Auto-detect database path
if not settings.database_url:
    if _in_docker():
        settings.database_url = "sqlite+aiosqlite:///./data/agent_platform.db"
    else:
        settings.database_url = "sqlite+aiosqlite:///./agent_platform.db"
