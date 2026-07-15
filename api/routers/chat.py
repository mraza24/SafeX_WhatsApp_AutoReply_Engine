"""POST /chat — the primary integration endpoint.

This is the seam a WhatsApp Business API / Twilio webhook handler (or a
future AI-agent "check_faq" tool) calls after receiving an inbound
message. The route itself does no matching — it validates the request
and delegates entirely to ``ReplyEngine.get_reply``.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends

from reply_engine import EngineResponse, IncomingMessage, ReplyEngine

from ..dependencies import get_engine

router = APIRouter(tags=["Reply Engine"])


@router.post(
    "/chat",
    response_model=EngineResponse,
    summary="Get the SafeX FAQ reply for an inbound message",
    description=(
        "Runs the incoming message through the Automated Reply Engine "
        "(keyword matching, then TF-IDF) and returns the best matching "
        "SafeX FAQ answer, or a polite fallback if no confident match is "
        "found. Every call is also written to the query log for auditing."
    ),
)
def chat(
    payload: IncomingMessage,
    engine: ReplyEngine = Depends(get_engine),
) -> EngineResponse:
    """Thin HTTP wrapper — all matching logic lives in ReplyEngine."""
    return engine.get_reply(payload.message)
