"""SSE stream generator for essay generation.

Splits the LLM output into [思考过程] (thinking) and [正文] (writing)
sections in real time, emitting SSE events for each phase.
"""
from __future__ import annotations

import json
from typing import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import Essay, User
from app.schemas import GenerateRequest
from app.services.openai_service import split_thinking_and_body, stream_essay


def _sse(event: str, data: dict | str) -> str:
    if isinstance(data, dict):
        data = json.dumps(data, ensure_ascii=False)
    return f"event: {event}\ndata: {data}\n\n"


async def essay_stream_generator(
    req: GenerateRequest,
    user: User,
    db: AsyncSession,
) -> AsyncIterator[str]:
    """Yield SSE events for the essay generation process."""
    full_text = ""
    # Buffer for real-time section detection
    buffer = ""
    in_thinking = False
    in_body = False
    body_started = False
    last_yielded = 0

    try:
        async for chunk in stream_essay(
            req.title,
            req.requirements,
            req.word_count,
            req.style,
            req.creativity_level,
        ):
            full_text += chunk
            buffer += chunk

            # Detect [思考过程] start
            if "[思考过程]" in buffer and not in_thinking:
                idx = buffer.index("[思考过程]")
                after = buffer[idx + len("[思考过程]") :]
                # Emit any accumulated thinking content
                if after:
                    yield _sse("thinking", {"content": after})
                    last_yielded = len(after)
                in_thinking = True
                buffer = after
                continue

            # Detect [正文] start — flush remaining thinking buffer
            if "[正文]" in buffer and not in_body:
                idx = buffer.index("[正文]")
                thinking_remainder = buffer[:idx]
                if thinking_remainder.strip():
                    yield _sse("thinking", {"content": thinking_remainder})
                in_body = True
                body_started = True
                buffer = buffer[idx + len("[正文]") :]
                # Emit any body content after the marker
                if buffer:
                    yield _sse("writing", {"content": buffer})
                    last_yielded = len(buffer)
                continue

            # While in thinking phase, stream new content
            if in_thinking and not in_body:
                yield _sse("thinking", {"content": chunk})
                buffer = ""  # reset after each yield to avoid re-scanning

            # While in body phase, stream new content
            if in_body:
                yield _sse("writing", {"content": chunk})
                buffer = ""

        # Parse final text into sections
        thinking, body = split_thinking_and_body(full_text)

        if not body:
            # If markers weren't found, treat everything as body
            body = full_text

        # Calculate word count (Chinese characters + alphanumeric words)
        char_count = len([c for c in body if c.strip()])
        word_count = max(char_count, len(body))

        # Persist to database
        essay = Essay(
            user_id=user.id,
            title=req.title,
            content=body,
            requirements=req.requirements,
            style=req.style,
            word_count=word_count,
        )
        db.add(essay)
        await db.commit()
        await db.refresh(essay)

        yield _sse(
            "done",
            {
                "essay_id": essay.id,
                "title": essay.title,
                "content": body,
                "word_count": word_count,
            },
        )

    except Exception as exc:
        yield _sse("error", {"detail": str(exc)})