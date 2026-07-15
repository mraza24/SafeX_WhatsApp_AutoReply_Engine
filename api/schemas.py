"""API-only response models.

These describe HTTP-layer concerns (health, error envelopes) that are
not part of the reusable ``reply_engine`` package — ``IncomingMessage``
and ``EngineResponse`` (the actual business contract) live there and
are imported directly by the routers.
"""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class HealthResponse(BaseModel):
    """Liveness/readiness payload for GET /health."""

    status: str = Field(..., description="'ok' when the engine is loaded and ready")
    faq_count: int = Field(..., description="Number of FAQ entries currently loaded")

    model_config = ConfigDict(
        json_schema_extra={"examples": [{"status": "ok", "faq_count": 15}]}
    )


class FaqCountResponse(BaseModel):
    """Payload for GET /faq-count."""

    faq_count: int = Field(..., description="Number of FAQ entries currently loaded")

    model_config = ConfigDict(json_schema_extra={"examples": [{"faq_count": 15}]})


class ErrorResponse(BaseModel):
    """Uniform error envelope returned by validation and error handlers."""

    error: str = Field(..., description="Machine-readable error code")
    detail: Any = Field(..., description="Human-readable detail or validation error list")

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "error": "validation_error",
                    "detail": [
                        {
                            "loc": ["body", "message"],
                            "msg": "String should have at least 1 character",
                            "type": "string_too_short",
                        }
                    ],
                }
            ]
        }
    )
