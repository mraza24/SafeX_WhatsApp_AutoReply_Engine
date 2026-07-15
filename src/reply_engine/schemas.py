"""Typed request/response contracts for the Reply Engine.

These models are the integration contract: teammates and the FastAPI
layer (Phase 3) depend on this shape, not on internal engine details.
"""
from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class IncomingMessage(BaseModel):
    """A single inbound WhatsApp message to be answered."""

    message: str = Field(..., min_length=1, description="Raw inbound WhatsApp text")
    sender_id: Optional[str] = Field(
        default=None, description="Optional WhatsApp sender identifier"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {"message": "What is SafeX Solutions?", "sender_id": "whatsapp:+15551234567"},
                {"message": "How do I reset my portal password?"},
            ]
        }
    )


class MatchCandidate(BaseModel):
    """One scored FAQ candidate returned by a matcher."""

    faq_id: str
    question: str
    score: float
    method: str


class EngineResponse(BaseModel):
    """The Reply Engine's structured answer to an incoming message."""

    reply: str
    matched: bool
    matched_faq_id: Optional[str] = None
    confidence: float
    method_used: str
    candidates: List[MatchCandidate] = Field(default_factory=list)

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "reply": (
                        "SafeX Solutions is a technology company offering AI/ML, "
                        "cybersecurity, and software internships with hands-on, "
                        "project-based training for students and early-career "
                        "professionals."
                    ),
                    "matched": True,
                    "matched_faq_id": "FAQ_001",
                    "confidence": 1.0,
                    "method_used": "keyword",
                    "candidates": [],
                },
                {
                    "reply": (
                        "I'm sorry, I couldn't find a confident answer to that in "
                        "the SafeX FAQ. Could you rephrase, or would you like me "
                        "to connect you with a support agent?"
                    ),
                    "matched": False,
                    "matched_faq_id": None,
                    "confidence": 0.0,
                    "method_used": "none",
                    "candidates": [],
                },
            ]
        }
    )
