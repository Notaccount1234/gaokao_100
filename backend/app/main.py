"""FastAPI application entrypoint — 高考作文生成系统."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.models.database import init_db
from app.routers import admin, auth, essays


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title=settings.app_name,
    description="基于 FastAPI + OpenAI SDK 的高考作文生成系统，运用提示工程策略生成满分级别作文。",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(essays.router)
app.include_router(admin.router)


@app.get("/")
async def root() -> dict:
    return {
        "app": settings.app_name,
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "register": "/api/auth/register",
            "login": "/api/auth/login",
            "generate": "/api/essays/generate",
            "essays": "/api/essays",
            "score": "/api/essays/score",
            "admin_users": "/api/admin/users",
        },
    }


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}