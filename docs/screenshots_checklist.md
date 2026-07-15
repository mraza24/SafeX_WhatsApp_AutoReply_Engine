# Screenshot Guide — SafeX Automated Reply Engine

13 screenshots, in the order you should capture them. Do #1–#12 now; #13 only after the GitHub push (Step 5).

**General rules for every screenshot:**
- Use a clean OS theme (no stray desktop clutter, no unrelated taskbar notifications).
- Increase terminal/editor font size before capturing (14–16pt) — screenshots get shrunk when embedded in docs/slides, and small text becomes unreadable.
- Save everything as `.png` directly into `docs/screenshots/` using the exact filename given.

---

### 01 — `01_Project_Folder_Structure.png`
- **Open:** VS Code (or your file explorer) at the project root, with the Explorer sidebar fully expanded down through `src/reply_engine/`, `api/`, `demo/`, `tests/`, `docs/`, `notebooks/`, `data/`.
- **Show:** the complete folder tree — this is the first proof of a modular, well-organized project.
- **Window size:** full screen / maximized editor window.
- **Terminal visible:** No — keep the integrated terminal panel closed for a clean sidebar shot.

### 02 — `02_Dependency_Install.png`
- **Open:** terminal, project root, venv activated.
- **Run:** `pip install -r requirements.txt`
- **Show:** the command and its final lines completing without errors (`Successfully installed ...` or a clean no-op if already installed).
- **Window size:** standard terminal window (roughly 1280×720 or your terminal's default maximized size).
- **Terminal visible:** Yes — this screenshot *is* the terminal.

### 03 — `03_CLI_Demo_Interactive.png`
- **Open:** terminal, project root.
- **Run:** `python demo/cli_demo.py`
- **Show:** all three sample exchanges in view at once:
  1. `What is SafeX Solutions?` → keyword match, confidence 1.00
  2. `How are we split into teams?` → falls through to TF-IDF, confidence ≈0.29
  3. `asdkj random gibberish message xyz` → fallback response
- **Window size:** maximize the terminal so all three exchanges fit without scrolling.
- **Terminal visible:** Yes.

### 04 — `04_Sample_IO_Demo.png`
- **Open:** terminal, project root.
- **Run:** `python demo/sample_io_demo.py`
- **Show:** the full batch of 8 input/output pairs (may need two screenshots if it doesn't fit one screen — that's fine, name the second `04b_Sample_IO_Demo.png`).
- **Window size:** maximized terminal.
- **Terminal visible:** Yes.

### 05 — `05_Test_Results.png`
- **Open:** terminal, project root.
- **Run:** `pytest tests/ -v`
- **Show:** the full scroll of test names (all `PASSED`) ending in the summary line `36 passed`.
- **Window size:** maximized terminal so the full run fits, or capture just the bottom half with the summary clearly visible.
- **Terminal visible:** Yes.

### 06 — `06_Evaluation_Notebook_Sweep.png`
- **Open:** `notebooks/02_evaluation.ipynb` in Jupyter or VS Code's notebook viewer, scrolled to **Section 5 — Confidence Threshold Sweep**, showing the `compare_matchers(...)` output table.
- **Show:** the full metrics table (matcher_name, threshold, accuracy, precision, recall, f1 columns all visible).
- **Window size:** maximized notebook window.
- **Terminal visible:** No.

### 07 — `07_Evaluation_Notebook_Chart.png`
- **Open:** same notebook, scrolled to **Section 6 — Accuracy & F1 vs. Threshold (Chart)**.
- **Show:** the two-panel matplotlib chart with the "chosen default (0.25)" reference line visible on both panels.
- **Window size:** maximized notebook window.
- **Terminal visible:** No.

### 08 — `08_FastAPI_Swagger_Overview.png`
- **Open:** terminal running `uvicorn api.main:app --reload`, then browser at `http://127.0.0.1:8000/docs`.
- **Show:** the collapsed Swagger UI endpoint list — API title/description at top, and `GET /`, `GET /health`, `GET /faq-count`, `POST /chat` all visible.
- **Window size:** maximized browser window.
- **Terminal visible:** No (browser-only shot; optionally take a bonus split-screen variant with the uvicorn terminal log visible alongside, but not required).

### 09 — `09_Swagger_Chat_Success.png`
- **Open:** same Swagger UI, `POST /chat` expanded and "Try it out" clicked.
- **Show:** the request body `{"message": "What is SafeX Solutions?"}` and the resulting `200` response with `"matched": true`, `"matched_faq_id": "FAQ_001"`.
- **Window size:** maximized browser window.
- **Terminal visible:** No.

### 10 — `10_Swagger_Chat_Fallback.png`
- **Open:** same endpoint, request body `{"message": "asdkj random gibberish message xyz"}`.
- **Show:** the `200` response with `"matched": false` and the polite fallback reply text.
- **Window size:** maximized browser window.
- **Terminal visible:** No.

### 11 — `11_Swagger_Validation_Error.png`
- **Open:** same endpoint, request body `{"message": ""}`.
- **Show:** the `422` response with `{"error": "validation_error", "detail": [...]}`.
- **Window size:** maximized browser window.
- **Terminal visible:** No.

### 12 — `12_Query_Logs_CSV.png`
- **Open:** `data/logs/query_logs.csv` in Excel, VS Code, or any spreadsheet viewer (capture **after** #03/#04/#09–#11 so the file has a realistic mix of rows).
- **Show:** the column headers (`timestamp, message, matched_faq_id, matcher_used, confidence, response, fallback`) and several logged rows, including at least one `fallback = True` row.
- **Window size:** maximized.
- **Terminal visible:** No.

### 13 — `13_GitHub_Repository.png` *(capture after Step 5 — GitHub Push)*
- **Open:** your repository's GitHub page in a browser, e.g. `https://github.com/<you>/SafeX_WhatsApp_FAQ_KnowledgeBase`.
- **Show:** the rendered README (badges + title visible at top) and the file/folder listing below it.
- **Window size:** maximized browser window.
- **Terminal visible:** No.

---

## Suggested capture order (matches the numbering)

Run things in this sequence so each screenshot's prerequisites are already satisfied:

1. `01` (folder structure) → 2. `02` (install) → 3. `03`, `04` (CLI demos, this also seeds the query log) → 4. `05` (pytest) → 5. `06`, `07` (notebook) → 6. `08`–`11` (Swagger, while uvicorn is running) → 7. `12` (query log, now has rows from steps 3/4/9/10) → 8. `13` (after the GitHub push, later).
