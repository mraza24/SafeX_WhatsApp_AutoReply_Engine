# Demo Recording Script

Two separate recordings are expected for the internship submission — keep them distinct:

- **Final Working Demo** (this document): a short, focused proof that the thing works — mostly screen, minimal narration.
- **Explanation Video** (5–15 min): you talking through architecture, design decisions, and tradeoffs (see the outline at the end of this file).

---

## Final Working Demo — Shot-by-Shot Script (target: ~3:30–4:00)

This is a **proof-of-function** recording, not the architecture talk — keep narration minimal (a caption or one short sentence per scene is enough). Deep explanation belongs in the Explanation Video below.

### Before you hit record

- Close unrelated windows/tabs and silence notifications.
- Increase terminal and browser font/zoom size (small text is unreadable once compressed for submission/upload).
- Delete `data/logs/query_logs.csv` right before recording (if it exists) — so the log file visibly gets created fresh during the demo, proving it's automatic, not staged.
- Have three windows ready to switch between: **Terminal**, **Browser** (for `/docs`), **VS Code** (for the notebook and folder view).
- Do a silent dry run once first — know exactly which window you're alt-tabbing to next.

### Shot list

| Time | Scene | What to do | What it proves |
|---|---|---|---|
| 0:00–0:15 | Intro card | On-screen text or spoken: *"SafeX Automated Reply Engine — Final Working Demo, [Your Name], Group 53"* | Sets context |
| 0:15–0:25 | Project structure | VS Code Explorer, folder tree expanded (same shot as screenshot `01`) | Modular, organized codebase |
| 0:25–1:15 | CLI demo | Terminal: `python demo/cli_demo.py`, then type in order: `What is SafeX Solutions?` → `How are we split into teams?` → `asdkj random gibberish message xyz` → `exit` | Keyword match, TF-IDF fallthrough, and safe fallback — the whole tiered pipeline in one take |
| 1:15–1:30 | Query log | Open `data/logs/query_logs.csv`, point at the 3 new rows (note the `fallback=True` one) | Logging is automatic, not staged |
| 1:30–1:45 | Test suite | Terminal: `pytest tests/ -v`, let it scroll, pause on `36 passed` | Verified correctness, not just "it ran once" |
| 1:45–2:00 | Start API | Terminal: `uvicorn api.main:app --reload`, wait for `Application startup complete` | Production-style server, not just a script |
| 2:00–2:15 | Swagger overview | Browser → `http://127.0.0.1:8000/docs`, show the endpoint list | REST API + auto-generated docs |
| 2:15–2:30 | Chat success | Swagger: `POST /chat` → Try it out → `{"message": "What is SafeX Solutions?"}` → Execute → show 200 response | Confident, correct match over HTTP |
| 2:30–2:45 | Chat fallback | Same endpoint → `{"message": "asdkj random gibberish message xyz"}` → show `"matched": false` | Never hallucinates a wrong answer |
| 2:45–2:55 | Validation error | Same endpoint → `{"message": ""}` → show the clean `422` payload | Real input validation, not just happy-path |
| 2:55–3:25 | Evaluation notebook | VS Code/Jupyter: `notebooks/02_evaluation.ipynb`, scroll to the threshold-sweep table, then the accuracy/F1 chart | One line: *"0.25 was chosen because it's the lowest threshold with zero false positives"* |
| 3:25–3:40 | Close | One sentence, spoken or on-screen: *"`POST /chat` is the contract the WhatsApp/Twilio layer will call — my part of Group 53's bot is ready to plug in."* | Integration-readiness |

### After recording

- Trim dead air at the very start/end.
- If any command's output scrolled too fast to read on camera, consider a brief pause-and-zoom in editing rather than re-running slower live (keeps the recording authentic to a real run).
- Export at 1080p if your recorder supports it — screenshots and video will both read better in the submission.

---

## Explanation Video Outline (5–15 min)

1. **Intro (30s)** — name, SafeX AI/ML Internship, Group 53, and explicitly state your scope: the Automated Reply Engine only, not the WhatsApp channel integration.
2. **Problem & Objective (1 min)** — what the engine needs to do, referencing the official Week 2 requirements.
3. **Architecture walkthrough (2–3 min)** — walk through the `docs/architecture.md` diagrams: the 3-layer system, the Reply Engine flow, and the Strategy Pattern class diagram.
4. **Matching strategy & tradeoffs (3–4 min)** — explain keyword vs. TF-IDF, show the evaluation notebook's threshold sweep, and explain *why* 0.25 was chosen (zero false positives, not just best accuracy).
5. **Live demo (3–4 min)** — same beats as the Final Working Demo above.
6. **Integration story (1–2 min)** — how `POST /chat` plugs into WhatsApp/Twilio, and the future RAG/agent upgrade path (Strategy Pattern makes new matchers a drop-in change).
7. **Wrap-up (30s)** — challenges faced, what you'd add with more time (see `docs/progress_report.md` → Future Improvements), thank you.
