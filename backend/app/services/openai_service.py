"""OpenAI SDK wrapper for essay generation and scoring."""
from __future__ import annotations

import json
import re
from typing import AsyncIterator

from openai import AsyncOpenAI

from app.core.config import settings
from app.prompts.system_prompt import SCORING_SYSTEM_PROMPT, SYSTEM_PROMPT

_client: AsyncOpenAI | None = None


def get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
        )
    return _client


def build_user_prompt(
    title: str,
    requirements: str,
    word_count: int,
    style: str,
    creativity_level: float,
) -> str:
    """Build the user-turn prompt that combines all parameters into a
    structured instruction set (Constraint Specification strategy)."""
    return (
        f"请根据以下要求撰写一篇高考满分作文：\n\n"
        f"【作文题目】{title}\n\n"
        f"【材料/要求】{requirements or '（无附加材料，请根据题目自行立意）'}\n\n"
        f"【文体】{style}\n"
        f"【目标字数】{word_count}字左右（正负不超过100字）\n"
        f"【创新度】{'高' if creativity_level > 0.7 else '中' if creativity_level > 0.4 else '保守'}"
        f"（创新度高则立意更独特、语言更大胆；保守则更稳健规范）\n\n"
        f"请严格按照系统提示中定义的流程输出：先[思考过程]，再[正文]。"
        f"务必确保立意深刻、结构严谨、语言有文采、论据丰富，达到高考满分水平。"
    )


def creativity_to_temperature(creativity_level: float) -> float:
    """Map creativity_level [0, 1] to temperature [0.3, 0.9]."""
    return round(0.3 + creativity_level * 0.6, 2)


async def stream_essay(
    title: str,
    requirements: str,
    word_count: int,
    style: str,
    creativity_level: float,
) -> AsyncIterator[str]:
    """Stream the essay generation token-by-token.

    Yields raw text chunks. The caller separates [思考过程] and [正文]
    sections by scanning for the markers.
    """
    client = get_client()
    temperature = creativity_to_temperature(creativity_level)
    user_prompt = build_user_prompt(
        title, requirements, word_count, style, creativity_level
    )

    stream = await client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=temperature,
        max_tokens=4096,
        stream=True,
    )

    async for chunk in stream:
        if not chunk.choices:
            continue
        delta = chunk.choices[0].delta.content
        if delta:
            yield delta


def split_thinking_and_body(text: str) -> tuple[str, str]:
    """Split the model output into (thinking, body) by [思考过程]/[正文] markers."""
    thinking = ""
    body = ""
    match = re.search(r"\[思考过程\](.*?)(?:\[正文\]|$)", text, re.DOTALL)
    if match:
        thinking = match.group(1).strip()
    body_match = re.search(r"\[正文\](.*)", text, re.DOTALL)
    if body_match:
        body = body_match.group(1).strip()
    else:
        # If no markers found, treat the whole thing as body
        body = text.strip()
    return thinking, body


async def score_essay(content: str) -> dict:
    """Call the model to score an essay. Returns parsed JSON dict."""
    client = get_client()
    response = await client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": SCORING_SYSTEM_PROMPT},
            {"role": "user", "content": f"请评分以下作文：\n\n{content}"},
        ],
        temperature=0.2,
        max_tokens=2048,
    )
    if not response.choices:
        raw = "{}"
    else:
        raw = response.choices[0].message.content or "{}"
    # Strip markdown code fences if present
    raw = re.sub(r"^```(?:json)?\s*", "", raw.strip(), flags=re.MULTILINE)
    raw = re.sub(r"\s*```$", "", raw.strip())
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {
            "total_score": 0,
            "dimensions": {},
            "overall_comment": "评分解析失败，请重试。",
            "_raw": raw,
        }
