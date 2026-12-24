"""Essay router: generate (SSE stream), list, get, delete, score."""
import json
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy import delete, select

from app.core.deps import DbDep, UserDep
from app.models.database import Essay
from app.routers._stream import essay_stream_generator
from app.schemas import (
    EssayBrief,
    EssayOut,
    GenerateRequest,
    ScoreRequest,
    ScoreResult,
)
from app.services.openai_service import score_essay, split_thinking_and_body

router = APIRouter(prefix="/api/essays", tags=["essays"])


@router.post("/generate")
async def generate_essay(
    req: GenerateRequest,
    user: UserDep,
    db: DbDep,
) -> StreamingResponse:
    """Generate a gaokao essay via SSE streaming.

    Events:
      event: thinking  data: {content}
      event: writing   data: {content}
      event: done      data: {essay_id, title, content, word_count}
      event: error     data: {detail}
    """
    return StreamingResponse(
        essay_stream_generator(req, user, db),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )


@router.get("", response_model=list[EssayBrief], include_in_schema=False)
@router.get("/", response_model=list[EssayBrief])
async def list_essays(user: UserDep, db: DbDep) -> list[Essay]:
    result = await db.execute(
        select(Essay)
        .where(Essay.user_id == user.id)
        .order_by(Essay.created_at.desc())
    )
    return list(result.scalars().all())


@router.get("/{essay_id}", response_model=EssayOut)
async def get_essay(essay_id: int, user: UserDep, db: DbDep) -> Essay:
    result = await db.execute(
        select(Essay).where(Essay.id == essay_id, Essay.user_id == user.id)
    )
    essay = result.scalar_one_or_none()
    if essay is None:
        raise HTTPException(status_code=404, detail="作文不存在")
    return essay


@router.delete("/{essay_id}", status_code=status.HTTP_200_OK)
async def delete_essay(essay_id: int, user: UserDep, db: DbDep) -> dict:
    result = await db.execute(
        select(Essay).where(Essay.id == essay_id, Essay.user_id == user.id)
    )
    essay = result.scalar_one_or_none()
    if essay is None:
        raise HTTPException(status_code=404, detail="作文不存在")
    await db.delete(essay)
    await db.commit()
    return {"detail": "已删除"}


@router.post("/{essay_id}/score", response_model=ScoreResult)
async def score_existing_essay(
    essay_id: int,
    user: UserDep,
    db: DbDep,
) -> ScoreResult:
    result = await db.execute(
        select(Essay).where(Essay.id == essay_id, Essay.user_id == user.id)
    )
    essay = result.scalar_one_or_none()
    if essay is None:
        raise HTTPException(status_code=404, detail="作文不存在")
    raw = await score_essay(essay.content)
    return ScoreResult(**raw)


@router.post("/score", response_model=ScoreResult)
async def score_custom_essay(payload: ScoreRequest, user: UserDep) -> ScoreResult:
    raw = await score_essay(payload.content)
    return ScoreResult(**raw)
