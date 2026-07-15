"""Operational endpoints: GET /health and GET /faq-count.

Kept separate from the chat router since these describe the service's
own state rather than performing any matching.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends

from reply_engine import ReplyEngine

from ..dependencies import get_engine
from ..schemas import FaqCountResponse, HealthResponse

router = APIRouter(tags=["System"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Liveness/readiness check",
    description="Returns 'ok' once the ReplyEngine (and its FAQ knowledge base) is loaded.",
)
def health(engine: ReplyEngine = Depends(get_engine)) -> HealthResponse:
    return HealthResponse(status="ok", faq_count=len(engine.knowledge_base))


@router.get(
    "/faq-count",
    response_model=FaqCountResponse,
    summary="Number of FAQs currently loaded",
    description="Useful for a quick sanity check that the knowledge base loaded correctly.",
)
def faq_count(engine: ReplyEngine = Depends(get_engine)) -> FaqCountResponse:
    return FaqCountResponse(faq_count=len(engine.knowledge_base))
