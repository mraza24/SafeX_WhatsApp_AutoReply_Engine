"""FastAPI application entry point.

A thin HTTP layer over the ``reply_engine`` package — all matching and
business logic lives there. This module only wires up routing,
middleware, error handling, and OpenAPI metadata.

Run with:
    uvicorn api.main:app --reload

Swagger UI:  http://127.0.0.1:8000/docs
ReDoc:       http://127.0.0.1:8000/redoc
"""
from __future__ import annotations

import logging
import time
from contextlib import asynccontextmanager
from typing import AsyncIterator, Awaitable, Callable

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .dependencies import get_engine
from .routers import chat, system

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("safex.api")


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Warm up the ReplyEngine singleton at startup instead of on first request."""
    engine = get_engine()
    logger.info("ReplyEngine ready with %d FAQ entries.", len(engine.knowledge_base))
    yield
    logger.info("Shutting down SafeX Reply Engine API.")


app = FastAPI(
    title="SafeX Automated Reply Engine API",
    description=(
        "REST API for the Automated Reply Engine component of SafeX Solutions' "
        "WhatsApp Auto-Reply Bot (Week 2 AI/ML Internship, Group 53).\n\n"
        "Designed as a thin, integration-ready layer: a WhatsApp Business API "
        "or Twilio webhook handler calls **POST /chat** with the inbound "
        "message and relays the returned `reply` back to the user. The same "
        "endpoint is ready to be wrapped as a tool for a future AI agent, or "
        "swapped onto a retrieval-augmented (RAG) backend without changing "
        "this contract."
    ),
    version="0.3.0",
    contact={"name": "SafeX Solutions — AI/ML Internship, Group 53"},
    lifespan=lifespan,
)

# Permissive by default so any future channel/agent integration (running on
# its own host) can call this API during development. Tighten allow_origins
# to specific hosts before a real production deployment.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Log method, path, status, and latency for every request (API logging)."""
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = (time.perf_counter() - start) * 1000
    logger.info(
        "%s %s -> %s (%.1fms)",
        request.method,
        request.url.path,
        response.status_code,
        duration_ms,
    )
    return response


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    _: Request, exc: RequestValidationError
) -> JSONResponse:
    """Return a clean, uniform 422 payload instead of the default trace."""
    return JSONResponse(
        status_code=422,
        content={"error": "validation_error", "detail": exc.errors()},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Never leak internals to the caller; log server-side and return a safe 500."""
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={"error": "internal_error", "detail": "Something went wrong. Please try again."},
    )


@app.get("/", tags=["System"], summary="API info")
def root() -> dict:
    return {
        "service": "SafeX Automated Reply Engine API",
        "docs": "/docs",
        "health": "/health",
    }


app.include_router(chat.router)
app.include_router(system.router)
