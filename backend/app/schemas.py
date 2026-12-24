"""Pydantic request/response schemas for all API endpoints."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


# ---------- Auth ----------
class UserCreate(BaseModel):
    username: str = Field(..., min_length=2, max_length=64)
    password: str = Field(..., min_length=6, max_length=128)


class UserOut(BaseModel):
    id: int
    username: str
    is_admin: bool
    created_at: datetime
    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    username: str | None = None


# ---------- Essay ----------
class GenerateRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="作文题目")
    requirements: str = Field("", max_length=2000, description="作文要求/材料")
    word_count: int = Field(800, ge=600, le=1500, description="目标字数")
    style: str = Field("议论", description="文体: 议论/记叙/抒情/散文")
    creativity_level: float = Field(0.7, ge=0.0, le=1.0, description="创新度 0-1")


class EssayOut(BaseModel):
    id: int
    title: str
    content: str
    requirements: str
    style: str
    word_count: int
    created_at: datetime
    model_config = {"from_attributes": True}


class EssayBrief(BaseModel):
    id: int
    title: str
    style: str
    word_count: int
    created_at: datetime
    model_config = {"from_attributes": True}


class ScoreRequest(BaseModel):
    content: str = Field(..., min_length=50, max_length=5000)


class ScoreDimension(BaseModel):
    score: float
    comment: str


class ScoreResult(BaseModel):
    total_score: float
    dimensions: dict[str, ScoreDimension]
    overall_comment: str


# ---------- Admin ----------
class AdminUserOut(BaseModel):
    id: int
    username: str
    is_admin: bool
    created_at: datetime
    essay_count: int = 0
    model_config = {"from_attributes": True}