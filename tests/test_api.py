"""API tests for the FastAPI integration layer.

These exercise the HTTP contract only — matcher/engine correctness is
already covered by test_engine.py, test_keyword_matcher.py, and
test_tfidf_matcher.py.
"""
from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_health_returns_ok() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["faq_count"] == 15


def test_faq_count() -> None:
    response = client.get("/faq-count")
    assert response.status_code == 200
    assert response.json()["faq_count"] == 15


def test_root_returns_service_info() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["service"] == "SafeX Automated Reply Engine API"


def test_chat_returns_matched_faq() -> None:
    response = client.post("/chat", json={"message": "What is SafeX Solutions?"})
    assert response.status_code == 200
    body = response.json()
    assert body["matched"] is True
    assert body["matched_faq_id"] == "FAQ_001"
    assert body["method_used"] == "keyword"


def test_chat_falls_through_to_tfidf() -> None:
    response = client.post("/chat", json={"message": "How are we split into teams?"})
    assert response.status_code == 200
    body = response.json()
    assert body["matched"] is True
    assert body["matched_faq_id"] == "FAQ_006"
    assert body["method_used"] == "tfidf"


def test_chat_falls_back_on_gibberish() -> None:
    response = client.post("/chat", json={"message": "zzxxqq blorptastic nonword"})
    assert response.status_code == 200
    body = response.json()
    assert body["matched"] is False
    assert body["method_used"] == "none"


def test_chat_accepts_optional_sender_id() -> None:
    response = client.post(
        "/chat", json={"message": "What is SafeX Solutions?", "sender_id": "whatsapp:+1555"}
    )
    assert response.status_code == 200


def test_chat_rejects_empty_message() -> None:
    response = client.post("/chat", json={"message": ""})
    assert response.status_code == 422
    body = response.json()
    assert body["error"] == "validation_error"


def test_chat_rejects_missing_message_field() -> None:
    response = client.post("/chat", json={})
    assert response.status_code == 422
    assert response.json()["error"] == "validation_error"


def test_openapi_schema_exposes_all_routes() -> None:
    response = client.get("/openapi.json")
    assert response.status_code == 200
    paths = response.json()["paths"]
    assert "/chat" in paths
    assert "/health" in paths
    assert "/faq-count" in paths
