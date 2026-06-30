from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.database import init_db
from app.api.agents import router as agents_router
from app.api.chat import router as chat_router
from app.api.tools import router as tools_router
from app.api.sessions import router as sessions_router
from app.api.logs import router as logs_router
from app.api.knowledge import router as knowledge_router
from app.api.templates import router as templates_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="AI Agent Platform",
    description="ReAct-based AI Agent platform with tool orchestration",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(agents_router)
app.include_router(chat_router)
app.include_router(tools_router)
app.include_router(sessions_router)
app.include_router(logs_router)
app.include_router(knowledge_router)
app.include_router(templates_router)


@app.get("/api/health")
async def health():
    return {"status": "ok"}
