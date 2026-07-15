"""Demonstrates the Reply Engine REST API.

Uses FastAPI's in-process TestClient, so it needs no server running and
produces deterministic output for screenshots/documentation — the exact
same app object (``api.main.app``) that ``uvicorn api.main:app``
serves.

To instead hit a real running server:
    uvicorn api.main:app --reload
    # then POST/GET http://127.0.0.1:8000/... with curl, Postman, etc.

Run with:
    python demo/api_demo.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"
for path in (SRC_DIR, ROOT_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from fastapi.testclient import TestClient  # noqa: E402

from api.main import app  # noqa: E402

client = TestClient(app)

SAMPLE_MESSAGES = [
    "What is SafeX Solutions?",
    "How are we split into teams?",  # falls through keyword -> tfidf
    "asdkj random gibberish message xyz",  # falls back
]


def show(title: str, response) -> None:
    print(title)
    print(f"  status: {response.status_code}")
    print(f"  body  : {json.dumps(response.json(), indent=2)}\n")


def main() -> None:
    print("=" * 70)
    print(" SafeX Reply Engine API Demo")
    print("=" * 70 + "\n")

    show("GET /health", client.get("/health"))
    show("GET /faq-count", client.get("/faq-count"))

    for message in SAMPLE_MESSAGES:
        show(f'POST /chat  {{"message": "{message}"}}', client.post("/chat", json={"message": message}))

    show(
        "POST /chat  (validation error: empty message)",
        client.post("/chat", json={"message": ""}),
    )


if __name__ == "__main__":
    main()
