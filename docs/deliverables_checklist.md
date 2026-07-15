# Week 2 Deliverables Checklist

Self-assessment against the official Week 2 requirements, as of the end of Phase 4. ✔ Completed · ⚠ Partially Completed · ❌ Missing

## Deliverables

| Deliverable | Status | Notes |
|---|---|---|
| Python project | ✔ | `src/reply_engine/`, `api/`, `demo/`, `tests/` |
| Jupyter Notebook | ✔ | `notebooks/02_evaluation.ipynb`, executed with real outputs and chart |
| Source Code | ✔ | Fully modular: engine, matchers, API, evaluation |
| Documentation | ✔ | README, `docs/architecture.md`, `docs/progress_report.md` (this Phase) |
| Screenshots | ⚠ | Checklist + `docs/screenshots/` folder ready; actual captures are a manual step — see `docs/screenshots_checklist.md` |
| GitHub Repository | ❌ | Not yet initialized as a git repo or pushed — no `git init` has been run |
| Final Working Demo | ⚠ | App is fully functional and demo-ready; the screen recording itself hasn't been made — see `demo/demo_script.md` |
| Progress Report | ✔ | `docs/progress_report.md` |
| 5–15 min Explanation Video | ❌ | Not recorded — outline ready in `demo/demo_script.md` |

## Required Technologies

| Technology | Status | Notes |
|---|---|---|
| Python | ✔ | 3.13 in this environment; 3.9+ supported |
| Pandas | ✔ | `knowledge_base.py`, `evaluation.py` |
| NumPy | ⚠ | Listed as a dependency and used transitively by pandas/scikit-learn, but not directly imported anywhere in our own code yet |
| spaCy or NLTK | ✔ | spaCy lemmatization in `preprocessing.py`, with an automatic regex fallback if the model isn't installed |
| FastAPI or Flask | ✔ | FastAPI (Phase 3) |
| Google Gemini API (optional) | ❌ | Deferred to optional Phase 5 — acceptable since explicitly optional |
| GitHub | ❌ | Same gap as "GitHub Repository" above |

## Scope Requirements

| Requirement | Status |
|---|---|
| Build the core matching logic | ✔ |
| Map inbound WhatsApp messages to the correct SafeX FAQ answer | ✔ |
| Support keyword matching and optionally lightweight NLP or an LLM | ✔ (keyword + TF-IDF + spaCy NLP; LLM optional, not yet built) |
| Keep the design modular for future integration | ✔ (Strategy Pattern, dependency injection, `factory.build_default_engine()`) |

## Critical Path to Submission-Ready

1. `git init`, commit, create the GitHub repo, push
2. Capture screenshots per `docs/screenshots_checklist.md`
3. Record the Final Working Demo and the Explanation Video per `demo/demo_script.md`
4. Fill in `[Your Name]` in `docs/progress_report.md`
