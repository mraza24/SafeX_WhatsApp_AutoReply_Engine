# SafeX Automated Reply Engine

![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688)
![Tests](https://img.shields.io/badge/tests-36%20passing-brightgreen)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

The **Automated Reply Engine** component of SafeX Solutions' WhatsApp Auto-Reply Bot — built for the Week 2 AI/ML Internship (Group 53).

Given an inbound WhatsApp message, the engine matches it against SafeX's FAQ knowledge base using a tiered **keyword → TF-IDF** matching strategy, and returns a confidence-scored answer or a safe fallback if it isn't sure. It's exposed as both an importable Python package and a REST API, ready to be wired into a WhatsApp/Twilio channel layer by the rest of the project team.

> **Scope note:** this repository implements the Reply Engine only — not the WhatsApp channel integration, which is owned by other members of Group 53.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Features](#features)
- [Architecture](#architecture)
- [Folder Structure](#folder-structure)
- [Installation](#installation)
- [Requirements](#requirements)
- [Running the CLI Demo](#running-the-cli-demo)
- [Running the FastAPI Server](#running-the-fastapi-server)
- [API Endpoints](#api-endpoints)
- [Example Requests & Responses](#example-requests--responses)
- [Evaluation Summary](#evaluation-summary)
- [Future Improvements](#future-improvements)
- [License](#license)

---

## Project Overview

A WhatsApp FAQ bot needs to turn free-text questions ("How long is the internship?", "is this paid or not??") into the right pre-written answer, reliably enough that it never confidently states something wrong. This project is that decision layer:

```
inbound message  →  Reply Engine  →  { reply, confidence, matched_faq_id, method_used }
```

It is deliberately built as a **standalone, framework-agnostic package** (`reply_engine`) with a thin **FastAPI** shell on top — so it can be called directly from Python, imported by a notebook, or hit over HTTP by a WhatsApp/Twilio webhook handler, without any of those callers needing to know how the matching works internally.

## Features

- **Tiered matching (Strategy Pattern):** a fast, explainable `KeywordMatcher` runs first; a `TfidfMatcher` (scikit-learn TF-IDF + cosine similarity) catches paraphrases the keyword layer misses.
- **Confidence-scored, never-hallucinate design:** every response carries a numeric confidence; below a data-driven threshold, the engine returns a polite fallback instead of guessing.
- **Data-driven thresholds:** the default confidence threshold (`0.25`) was chosen via an evaluation sweep, not intuition — see [Evaluation Summary](#evaluation-summary).
- **CSV query logging:** every interaction (timestamp, message, matched FAQ, matcher used, confidence, fallback flag) is auto-logged to `data/logs/query_logs.csv` for auditing.
- **REST API with OpenAPI/Swagger docs:** `POST /chat`, `GET /health`, `GET /faq-count`, built on FastAPI with request validation, structured error handling, and interactive docs.
- **36 automated tests** covering the knowledge base, both matchers, the engine's fallback/threshold logic, logging, and the API layer.
- **Evaluation notebook:** compares both matchers on a labeled 26-query dataset with accuracy/precision/recall/F1 and a threshold-sweep chart.
- **Modular by design:** new matchers (Sentence Transformers, a Gemini fallback) plug in by subclassing `BaseMatcher` — nothing else has to change.

## Architecture

```mermaid
flowchart LR
    subgraph Channel["Channel Layer (owned by teammates)"]
        WA["WhatsApp Business API / Twilio Webhook"]
    end

    subgraph Engine["Reply Engine (this repo)"]
        API["FastAPI\nPOST /chat"]
        RE["ReplyEngine"]
        KW["KeywordMatcher"]
        TF["TfidfMatcher"]
        KB["KnowledgeBase\n(safex_faq.csv)"]
        LOG["QueryLogger\n(query_logs.csv)"]
    end

    WA -->|"inbound message"| API
    API --> RE
    RE --> KW
    RE --> TF
    KW --> KB
    TF --> KB
    RE --> LOG
    RE -->|"EngineResponse"| API
    API -->|"reply"| WA
```

Full details — the request/response sequence, the Strategy Pattern class layout, and per-matcher scoring logic — are in **[docs/architecture.md](docs/architecture.md)**.

## Folder Structure

```
SafeX_WhatsApp_FAQ_KnowledgeBase/
├── README.md                      # This file
├── LICENSE                        # MIT
├── requirements.txt                # Pinned dependencies
├── pyproject.toml                  # Packaging config (src-layout, editable install)
├── .env.example                    # Template for GEMINI_API_KEY (Phase 5, optional)
├── .gitignore
│
├── data/
│   ├── raw/safex_faq.csv           # SafeX FAQ knowledge base (15 entries)
│   ├── eval/labeled_queries.csv    # 26 labeled queries for evaluation
│   ├── processed/                  # Reserved for cached/cleaned FAQ data
│   └── logs/query_logs.csv         # Auto-generated audit log (git-ignored)
│
├── src/reply_engine/               # The core, framework-agnostic package
│   ├── config.py                   # Paths, thresholds, feature flags
│   ├── preprocessing.py            # spaCy lemmatization (regex fallback if model missing)
│   ├── knowledge_base.py           # KnowledgeBase / FAQEntry — loads & validates the CSV
│   ├── schemas.py                  # IncomingMessage, EngineResponse, MatchCandidate (Pydantic)
│   ├── matchers/
│   │   ├── base.py                 # BaseMatcher — the Strategy Pattern contract
│   │   ├── keyword_matcher.py      # KeywordMatcher
│   │   └── tfidf_matcher.py        # TfidfMatcher
│   ├── engine.py                   # ReplyEngine — orchestrates matchers + fallback
│   ├── logging_utils.py            # QueryLogger — CSV audit logging
│   ├── factory.py                  # build_default_engine() — single source of engine wiring
│   └── evaluation.py               # evaluate_matcher() / compare_matchers() metrics
│
├── api/                             # Thin FastAPI integration layer
│   ├── main.py                     # App, middleware, exception handlers, lifespan
│   ├── dependencies.py             # get_engine() — cached singleton via DI
│   ├── schemas.py                  # API-only models (health, error envelope)
│   └── routers/
│       ├── chat.py                 # POST /chat
│       └── system.py               # GET /health, GET /faq-count
│
├── demo/
│   ├── cli_demo.py                 # Interactive terminal chat loop
│   ├── sample_io_demo.py           # Deterministic batch input/output demo
│   ├── api_demo.py                 # Scripted walkthrough of every API endpoint
│   └── demo_script.md              # Screen-recording script (see docs)
│
├── notebooks/
│   └── 02_evaluation.ipynb         # Matcher comparison, threshold sweep, chart
│
├── tests/                           # 36 pytest tests (engine, matchers, KB, logging, API)
│
└── docs/
    ├── architecture.md
    ├── progress_report.md
    ├── screenshots_checklist.md
    └── screenshots/                # Your captured screenshots go here
```

## Installation

```bash
git clone <your-repo-url> SafeX_WhatsApp_FAQ_KnowledgeBase
cd SafeX_WhatsApp_FAQ_KnowledgeBase

python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
pip install -e .                      # installs the reply_engine package (editable)
python -m spacy download en_core_web_sm   # optional but recommended
```

> The engine still runs without the spaCy model — `preprocessing.py` falls back to a lightweight regex tokenizer automatically.

## Requirements

| Category | Library |
|---|---|
| Data | `pandas`, `numpy` |
| NLP | `spacy` (lemmatization; regex fallback built in) |
| Matching | `scikit-learn` (TF-IDF + cosine similarity) |
| API | `fastapi`, `uvicorn[standard]`, `pydantic` |
| Testing | `pytest`, `httpx` (FastAPI `TestClient`) |
| Evaluation | `matplotlib`, `jupyter` |

Full pinned versions in [`requirements.txt`](requirements.txt). Python 3.9+ required.

## Running the CLI Demo

```bash
python demo/cli_demo.py          # interactive chat loop
python demo/sample_io_demo.py    # fixed batch of 8 sample queries, deterministic output
```

Both use `build_default_engine()`, so they run the full keyword→TF-IDF pipeline with logging enabled — check `data/logs/query_logs.csv` afterward to see every interaction recorded.

## Running the FastAPI Server

```bash
uvicorn api.main:app --reload
```

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc
- **OpenAPI schema:** http://127.0.0.1:8000/openapi.json

Or run the scripted API walkthrough without starting a server at all:

```bash
python demo/api_demo.py
```

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/` | Service info + links |
| `GET` | `/health` | Liveness check; confirms the engine and FAQ knowledge base are loaded |
| `GET` | `/faq-count` | Number of FAQ entries currently loaded |
| `POST` | `/chat` | Main endpoint — takes an inbound message, returns the matched FAQ reply |

## Example Requests & Responses

```bash
curl http://127.0.0.1:8000/health
# {"status": "ok", "faq_count": 15}

curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is SafeX Solutions?"}'
```
```json
{
  "reply": "SafeX Solutions is a technology company offering AI/ML, cybersecurity, and software internships with hands-on, project-based training for students and early-career professionals.",
  "matched": true,
  "matched_faq_id": "FAQ_001",
  "confidence": 1.0,
  "method_used": "keyword",
  "candidates": [
    {"faq_id": "FAQ_001", "question": "What is SafeX Solutions?", "score": 1.0, "method": "keyword"}
  ]
}
```

A paraphrase with **zero keyword overlap** — the keyword matcher scores 0, so the engine falls through to TF-IDF:

```bash
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "How are we split into teams?"}'
```
```json
{
  "reply": "Interns are organized into small groups (e.g., Group 53) for collaborative project work, with each member responsible for a specific module of the shared project.",
  "matched": true,
  "matched_faq_id": "FAQ_006",
  "confidence": 0.2887,
  "method_used": "tfidf",
  "candidates": [
    {"faq_id": "FAQ_006", "question": "How are interns divided into groups?", "score": 0.2887, "method": "tfidf"}
  ]
}
```

An out-of-scope message — the engine abstains instead of guessing:

```json
{
  "reply": "I'm sorry, I couldn't find a confident answer to that in the SafeX FAQ. Could you rephrase, or would you like me to connect you with a support agent?",
  "matched": false,
  "matched_faq_id": null,
  "confidence": 0.0,
  "method_used": "none",
  "candidates": []
}
```

An invalid request (empty message) returns a structured `422`:

```json
{"error": "validation_error", "detail": [{"loc": ["body", "message"], "msg": "String should have at least 1 character", "type": "string_too_short"}]}
```

## Evaluation Summary

Evaluated both matchers against `data/eval/labeled_queries.csv` (26 queries: 22 answerable + 4 deliberately unanswerable) across a confidence-threshold sweep — full detail and chart in [`notebooks/02_evaluation.ipynb`](notebooks/02_evaluation.ipynb).

| Threshold | Matcher | Accuracy | Precision | Recall | F1 | False Positives |
|---|---|---|---|---|---|---|
| 0.25 (**default**) | Keyword | 92.3% | 1.00 | 0.91 | 0.9524 | 0 |
| 0.25 (**default**) | TF-IDF | 92.3% | 1.00 | 0.91 | 0.9524 | 0 |
| 0.10–0.20 | Both | 92.3% | 0.91–0.95 | 0.95–1.00 | 0.9524 | 1–2 |
| 0.30 | Both | 77–88% | 1.00 | 0.73–0.86 | 0.83–0.93 | 0 |

**`0.25` is the recommended default** for both matchers: it's the lowest threshold that reaches **zero false positives** — the engine never confidently returns a wrong FAQ, only abstains. See [Recommendation](notebooks/02_evaluation.ipynb) for the full reasoning.

## Future Improvements

- **Sentence-Transformer matcher** — real semantic embeddings as a third tier, for paraphrases with near-zero lexical overlap (the current known weak spot).
- **Gemini API fallback matcher** — LLM-grounded last resort, feature-flagged so the core demo never depends on external API availability.
- **Vector database (FAISS/Chroma)** — upgrade path toward a full RAG pipeline once the FAQ set grows beyond what TF-IDF handles well.
- **Multi-turn context** — currently every message is matched independently; conversation history would improve disambiguation.
- **AI-agent tool wrapper** — `ReplyEngine.get_reply()` is already a single typed function, ready to be exposed as a tool call for an agent framework.
- **Real WhatsApp/Twilio integration** — this repo exposes the contract (`POST /chat`); wiring it to a live webhook is the next integration step with the rest of Group 53.

## License

[MIT](LICENSE) — see the LICENSE file for details.
