# Week 2 Progress Report

**Intern:** [Your Name] — Group 53
**Project:** WhatsApp Auto-Reply Bot
**My Module:** Automated Reply Engine
**Internship:** SafeX Solutions — AI/ML Internship
**Report Date:** 2026-07-16

---

## Week 2 Objective

Design, build, and document the **Automated Reply Engine** component of SafeX Solutions' WhatsApp Auto-Reply Bot: given an inbound WhatsApp message, determine the correct SafeX FAQ response using keyword matching, NLP, and/or an LLM — as a standalone, modular component ready for later integration with the rest of Group 53's work (the WhatsApp channel layer, message routing, etc.).

## My Individual Contribution

My responsibility was scoped strictly to the Reply Engine — not the WhatsApp integration itself. Within that scope, I built:

- A 15-entry SafeX FAQ knowledge base (`data/raw/safex_faq.csv`) with curated keywords per entry
- A **tiered matching pipeline** using the Strategy Pattern: a `KeywordMatcher` (rule-based overlap) tried first, falling through to a `TfidfMatcher` (scikit-learn TF-IDF + cosine similarity) for paraphrases
- A confidence-scoring and fallback system so the engine never fabricates an answer — it abstains below a data-driven threshold
- CSV-based query logging for auditability
- A REST API (FastAPI) exposing `POST /chat`, `GET /health`, `GET /faq-count` with full OpenAPI/Swagger documentation
- A 26-query labeled evaluation set and a notebook comparing both matchers with accuracy/precision/recall/F1 across a threshold sweep
- 36 automated tests covering the knowledge base, both matchers, the engine's orchestration logic, logging, and the API layer
- CLI and API demo scripts, plus this documentation set

## Technologies Used

| Category | Tools |
|---|---|
| Language | Python 3.13 |
| Data handling | pandas, NumPy |
| NLP preprocessing | spaCy (`en_core_web_sm`), with a built-in regex-tokenizer fallback |
| Matching | scikit-learn (`TfidfVectorizer`, cosine similarity) |
| Data validation / contracts | Pydantic v2 |
| API framework | FastAPI + Uvicorn |
| Testing | pytest, FastAPI `TestClient` (httpx) |
| Evaluation & visualization | Jupyter, matplotlib |
| Version control | Git / GitHub |

## Challenges Faced

1. **A single unescaped comma broke the entire FAQ dataset.** One FAQ answer ("...available Monday to Saturday, 9 AM to 6 PM...") contained a comma but wasn't CSV-quoted, which caused `pandas.read_csv` to throw a tokenizing error on load — not an obviously related error message to the actual cause.
2. **Picking a confidence threshold by intuition would have been guesswork.** An initial "reasonable-sounding" threshold (0.3) turned out to reject a valid match by a hair (a keyword score of exactly 0.2 fell just short), and there was no principled way to know if 0.3, or 0.25, or 0.4 was actually better without measuring it.
3. **The keyword matcher is precise but brittle.** Queries with correct intent but different vocabulary (e.g. *"How are we split into teams?"* vs. the FAQ's `group|team|batch` keywords) sometimes had zero keyword overlap at all.
4. **Balancing precision vs. recall.** A lower threshold answered more questions correctly but also occasionally answered confidently with the *wrong* FAQ — arguably worse for a support bot than a graceful fallback.
5. **Running a `src/`-layout package without installing it everywhere.** Demo scripts, tests, and the FastAPI app (`uvicorn api.main:app`) all needed to resolve the `reply_engine` package consistently.

## Solutions Implemented

1. Fixed the CSV by quoting the offending field, and added `KnowledgeBase` validation (`REQUIRED_COLUMNS` check, `FileNotFoundError`/`ValueError` on malformed input) so a similar issue fails loudly and specifically next time, with tests (`test_knowledge_base.py`) locking the behavior in.
2. Built `evaluation.py` and a 26-query labeled dataset (`data/eval/labeled_queries.csv`, including deliberately unanswerable queries), then ran a full threshold sweep (0.10 → 0.50) in `notebooks/02_evaluation.ipynb`. `0.25` was chosen as the lowest threshold that reaches **zero false positives** on the labeled set while keeping the best observed F1 (`0.9524`) — a measured decision, not a guess.
3. Added `TfidfMatcher` as a second tier in the Strategy Pattern (`BaseMatcher` → `KeywordMatcher` / `TfidfMatcher`), so the engine falls through to a looser, cosine-similarity-based match when keyword overlap is zero or weak — recovering cases like the "split into teams" example above.
4. Made false positives the design priority: the engine treats a *wrong confident answer* as worse than an honest fallback, which directly drove the threshold-selection criterion in point 2.
5. Used a `pyproject.toml` with `src`-layout packaging plus an editable install (`pip install -e .`), and added defensive `sys.path` insertion in standalone scripts (`demo/*.py`) so the project runs correctly whether or not it's been formally installed.

## Results

- **36/36 automated tests passing** (knowledge base, keyword matcher, TF-IDF matcher, engine orchestration/fallback, logging, API).
- **Evaluation (at the default threshold of 0.25):** 92.3% accuracy, 1.00 precision, 0.91 recall, 0.9524 F1, **zero false positives**, on the 26-query labeled set.
- A working CLI demo, a working REST API with interactive Swagger docs, and an executed evaluation notebook with a real (not fabricated) threshold-sweep chart.
- A fully modular codebase: adding a new matcher (Sentence Transformers, Gemini) requires writing one new class — no changes to the engine, the API, or existing tests.

## Skills Learned

- Applying the **Strategy Pattern** to make ML/NLP components genuinely swappable, not just theoretically decoupled
- Practical use of **TF-IDF and cosine similarity** for lightweight semantic matching without needing embeddings or an external API
- **Threshold tuning as an empirical exercise** — sweeping a metric and reading precision/recall tradeoffs off a table instead of guessing a "reasonable" number
- **FastAPI internals:** dependency injection (`Depends` + `lru_cache` singletons), `lifespan` startup hooks, custom exception handlers, and OpenAPI schema customization via Pydantic `json_schema_extra`
- Designing a **CSV audit-logging layer** that's fully decoupled from business logic (injected as an optional dependency, not hardwired into the engine)
- Writing **pytest fixtures and test suites for a matching/ranking system**, including deliberately constructing test cases around known matcher weaknesses (paraphrases, ambiguous queries, out-of-scope input)
- Structuring a **`src`-layout Python package** for a portfolio project (editable installs, avoiding import-path hacks)

## Future Improvements

- Add a **Sentence-Transformer matcher** as a third tier for paraphrases with near-zero lexical overlap — the current architecture's known limitation.
- Add an optional **Gemini API fallback matcher**, feature-flagged so it never breaks the offline/free demo path.
- Expand the FAQ knowledge base and labeled evaluation set as real SafeX FAQ content becomes available, and re-run the threshold sweep at that larger scale.
- Explore a lightweight **vector database** (FAISS/Chroma) as the natural next step toward a RAG-based backend.
- Coordinate with the rest of Group 53 to wire `POST /chat` into the actual WhatsApp Business API / Twilio webhook handler.
