# Architecture — SafeX Automated Reply Engine

This document explains how the Reply Engine is built internally: the request/response flow, the two matching strategies, confidence scoring, logging, and the FastAPI integration layer. For setup/usage, see the root [README.md](../README.md).

---

## 1. Overall System Architecture

The engine is built in three layers so that it can be developed, tested, and demoed entirely on its own — the WhatsApp/Twilio channel layer (owned by other members of Group 53) only ever needs to know about `POST /chat`.

```mermaid
flowchart TB
    subgraph L1["Layer 1 — Channel (owned by teammates)"]
        WA["WhatsApp Business API / Twilio Webhook"]
    end

    subgraph L2["Layer 2 — Reply Engine (this repo)"]
        direction TB
        API["FastAPI (api/)\nPOST /chat · GET /health · GET /faq-count"]
        RE["ReplyEngine\n(src/reply_engine/engine.py)"]
        MATCHERS["Matchers (Strategy Pattern)\nKeywordMatcher → TfidfMatcher"]
        KB["KnowledgeBase\n(safex_faq.csv)"]
        LOGGER["QueryLogger\n(query_logs.csv)"]

        API --> RE
        RE --> MATCHERS
        MATCHERS --> KB
        RE --> LOGGER
    end

    subgraph L3["Layer 3 — Delivery (owned by teammates)"]
        SEND["Send reply back via WhatsApp/Twilio"]
    end

    WA -->|"inbound message"| API
    API -->|"EngineResponse"| WA
    WA --> SEND
```

**Why this shape:** the engine never talks to WhatsApp directly, and the FastAPI layer never contains matching logic — it only validates input and calls `ReplyEngine.get_reply()`. This keeps the core package (`reply_engine`) importable and testable from anywhere: a notebook, a CLI script, a pytest fixture, or an HTTP request, with identical behavior in every case.

---

## 2. Reply Engine Flow

```mermaid
flowchart TD
    A["Incoming message"] --> B["preprocess()\nlowercase, lemmatize, remove stopwords\n(spaCy, regex fallback)"]
    B --> C{"KeywordMatcher.match()"}
    C -->|"top score ≥ 0.25"| D["Build response\nmethod_used = keyword"]
    C -->|"top score < 0.25\nor no candidates"| E{"TfidfMatcher.match()"}
    E -->|"top score ≥ 0.25"| F["Build response\nmethod_used = tfidf"]
    E -->|"top score < 0.25\nor no candidates"| G["Best-of-all-candidates\nstill ≥ 0.25?"]
    G -->|"yes"| H["Build response\n(rescue path)"]
    G -->|"no"| I["Fallback response\nmatched = false"]
    D --> J["QueryLogger.log()"]
    F --> J
    H --> J
    I --> J
    J --> K["Return EngineResponse"]
```

Each matcher is tried **in priority order** (cheap/precise first). The engine stops at the first matcher whose top candidate clears its threshold — it does not run every matcher on every request unless the earlier ones come up empty. This keeps typical latency low (keyword matching is O(FAQs), microseconds) while still falling through to the more expensive TF-IDF comparison only when needed.

---

## 3. Keyword Matcher

`src/reply_engine/matchers/keyword_matcher.py`

Each FAQ has a curated, pipe-separated `keywords` field (e.g. `fee|fees|cost|price|charge|registration`). The matcher scores a query by **what fraction of the query's own tokens are covered by a given FAQ's keyword set**:

```
score(faq) = |query_tokens ∩ faq.keywords| / |query_tokens|
```

This is a recall-style score from the query's perspective — a 3-word query where 2 words hit an FAQ's keyword set scores `0.67`, regardless of how many keywords that FAQ happens to have. Candidates are sorted descending and the top `k` returned.

**Strength:** instant, fully explainable, near-perfect precision on exact/expected phrasing.
**Weakness:** zero tolerance for paraphrasing — a query sharing no vocabulary with the FAQ's keyword list scores `0` even if it means the same thing (e.g. *"How are we split into teams?"* vs. keywords `group|groups|team|batch`).

---

## 4. TF-IDF Matcher

`src/reply_engine/matchers/tfidf_matcher.py`

At construction time, the matcher builds a TF-IDF matrix (via scikit-learn's `TfidfVectorizer`) over each FAQ's `question + keywords` text. At query time, it vectorizes the (already preprocessed) message the same way and ranks FAQs by **cosine similarity**:

```
score(faq) = cosine_similarity(tfidf(query), tfidf(faq.question + faq.keywords))
```

Because both sides go through the same `preprocess()` pipeline (lemmatization + stopword removal), the comparison happens on normalized word roots rather than raw text, which is what lets it catch partial vocabulary overlap that keyword matching's exact-set intersection misses.

**Strength:** recovers paraphrases with partial lexical overlap; still 100% local, free, and explainable (no external API, no model download beyond scikit-learn itself).
**Weakness:** still fundamentally lexical — a query with *almost no* shared word roots with the FAQ's own phrasing (e.g. *"Do you offer any certification once finished?"* vs. FAQ_004's wording) can still score below threshold. This is the known gap a Sentence-Transformer or LLM-based matcher would close (see README → Future Improvements).

---

## 5. Confidence Scoring

Both matchers return scores on a comparable **0–1 scale**, but they are independently configurable in `src/reply_engine/config.py`:

```python
CONFIDENCE_THRESHOLD = 0.25          # used by KeywordMatcher (via engine default) and as the engine's final fallback comparison
TFIDF_CONFIDENCE_THRESHOLD = 0.25    # TfidfMatcher's own threshold
```

`BaseMatcher` accepts an optional `threshold` in its constructor; when a matcher doesn't set one (like `KeywordMatcher`), `ReplyEngine` falls back to its own `self.threshold`. This means each matcher can be independently retuned later without touching the engine's orchestration logic.

**Why 0.25, specifically:** it was not guessed — it's the output of a threshold sweep (0.10 → 0.50) run against `data/eval/labeled_queries.csv` in `notebooks/02_evaluation.ipynb`. `0.25` is the lowest threshold at which **both matchers reach zero false positives** (never confidently returns the wrong FAQ) while still achieving the best F1 score (`0.9524`) observed across the sweep. See the notebook for the full accuracy/precision/recall/F1 table and chart.

---

## 6. Logging

`src/reply_engine/logging_utils.py`

`QueryLogger` is a thin CSV writer, injected into `ReplyEngine` as an optional constructor argument (`logger: Optional[QueryLogger] = None`) — the engine's own logic is completely unaware of *how* logging happens, only that `self.logger.log(message, response)` gets called once per `get_reply()` call, right before returning.

Each row in `data/logs/query_logs.csv`:

| Column | Example |
|---|---|
| `timestamp` | `2026-07-15T00:51:36+00:00` |
| `message` | `What is SafeX Solutions?` |
| `matched_faq_id` | `FAQ_001` |
| `matcher_used` | `keyword` |
| `confidence` | `1.0` |
| `response` | *(the full reply text)* |
| `fallback` | `False` |

The file and its header are created automatically on first use (`QueryLogger.__init__` calls `mkdir(parents=True, exist_ok=True)` and writes the header if the file doesn't already exist) — no manual setup step required.

---

## 7. FastAPI Layer

`api/` is intentionally thin: no matching logic lives here, only HTTP concerns.

| File | Responsibility |
|---|---|
| `api/main.py` | App instance, OpenAPI metadata, CORS, request-logging middleware, validation/exception handlers, `lifespan` startup hook |
| `api/dependencies.py` | `get_engine()` — an `lru_cache`-backed singleton, injected into routes via FastAPI's `Depends` |
| `api/routers/chat.py` | `POST /chat` — validates `IncomingMessage`, calls `engine.get_reply(payload.message)`, returns it directly (it's already an `EngineResponse` Pydantic model) |
| `api/routers/system.py` | `GET /health`, `GET /faq-count` — read-only introspection of the engine's state |
| `api/schemas.py` | API-only models (`HealthResponse`, `ErrorResponse`) that don't belong in the reusable `reply_engine` package |

**Dependency injection, not global state:** `get_engine()` is cached with `functools.lru_cache(maxsize=1)`, so the same `ReplyEngine` instance (and its already-fitted TF-IDF matrix) is reused across every request instead of being rebuilt per call. The `lifespan` context manager calls `get_engine()` once at startup, so the TF-IDF fit cost is paid before the server starts accepting traffic, not on the first user's request.

**Error handling:** a `RequestValidationError` handler returns a uniform `{"error": "validation_error", "detail": [...]}` 422 payload (instead of FastAPI's default trace format), and a catch-all `Exception` handler logs server-side and returns a generic `{"error": "internal_error", ...}` 500 — callers never see a raw stack trace.

---

## 8. Request/Response Flow (Sequence Diagram)

```mermaid
sequenceDiagram
    participant Client as WhatsApp/Twilio<br/>(or curl / Swagger UI)
    participant API as FastAPI<br/>(api/routers/chat.py)
    participant Engine as ReplyEngine
    participant KW as KeywordMatcher
    participant TF as TfidfMatcher
    participant Logger as QueryLogger

    Client->>API: POST /chat {"message": "..."}
    API->>API: validate IncomingMessage (Pydantic)
    API->>Engine: get_reply(message)
    Engine->>Engine: preprocess(message)
    Engine->>KW: match(processed_text)
    KW-->>Engine: candidates (or [])
    alt top keyword score >= threshold
        Engine->>Engine: build matched response
    else falls through
        Engine->>TF: match(processed_text)
        TF-->>Engine: candidates (or [])
        alt top tfidf score >= threshold
            Engine->>Engine: build matched response
        else
            Engine->>Engine: build fallback response
        end
    end
    Engine->>Logger: log(message, response)
    Engine-->>API: EngineResponse
    API-->>Client: 200 OK {reply, matched, confidence, ...}
```

---

## 9. Strategy Pattern

The matcher hierarchy is the textbook Strategy Pattern: `ReplyEngine` holds a list of interchangeable `BaseMatcher` implementations and never inspects which concrete type it's calling.

```mermaid
classDiagram
    class BaseMatcher {
        <<abstract>>
        +str name
        +float threshold
        +KnowledgeBase knowledge_base
        +match(processed_text, top_k) List~MatchCandidate~
    }
    class KeywordMatcher {
        +name = "keyword"
        +match(processed_text, top_k)
    }
    class TfidfMatcher {
        +name = "tfidf"
        +match(processed_text, top_k)
        -TfidfVectorizer _vectorizer
        -_faq_matrix
    }
    class ReplyEngine {
        +KnowledgeBase knowledge_base
        +List~BaseMatcher~ matchers
        +float threshold
        +QueryLogger logger
        +get_reply(message) EngineResponse
    }

    BaseMatcher <|-- KeywordMatcher
    BaseMatcher <|-- TfidfMatcher
    ReplyEngine o-- "1..*" BaseMatcher : runs in priority order
    ReplyEngine --> KnowledgeBase
    ReplyEngine --> QueryLogger
```

**Why this matters for future phases:** adding a Sentence-Transformer matcher or a Gemini-fallback matcher (Phase 5, optional) means writing one new class that subclasses `BaseMatcher` and implements `match()` — `ReplyEngine`, `factory.build_default_engine()`, and the FastAPI layer require zero changes. This is also what makes the engine easy to expose as a single tool call for a future AI agent, or to swap onto a vector-store-backed retriever for a RAG pipeline: the `get_reply(message) -> EngineResponse` contract stays exactly the same.
