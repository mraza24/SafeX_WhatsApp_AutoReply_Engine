# Screenshot Guide (Final) — SafeX Automated Reply Engine

14 screenshots. The repository is now live at **https://github.com/mraza24/SafeX_WhatsApp_AutoReply_Engine**, so the GitHub-dependent shots (13–14) can be captured any time from here.

**General rules for every screenshot:**
- Clean OS theme, no stray desktop clutter or notifications.
- Increase terminal/editor/browser font size before capturing (14–16pt) — screenshots shrink when embedded elsewhere.
- Save as `.png` into `docs/screenshots/` using the exact filename given.

---

### Local Project

**01 — `01_Project_Folder_Structure.png`**
- Open: VS Code, Explorer fully expanded through `src/reply_engine/`, `api/`, `demo/`, `tests/`, `docs/`, `notebooks/`, `data/`.
- Show: the complete folder tree.
- Window: maximized. Terminal visible: No.

**02 — `02_Dependency_Install.png`**
- Open: terminal, venv activated. Run `pip install -r requirements.txt`.
- Show: command completing cleanly.
- Window: standard terminal. Terminal visible: Yes.

### CLI

**03 — `03_CLI_Demo_Interactive.png`**
- Run `python demo/cli_demo.py`; ask `What is SafeX Solutions?`, `How are we split into teams?`, `asdkj random gibberish message xyz`.
- Show: all three exchanges (keyword match, TF-IDF fallthrough, fallback) in one view.
- Window: maximized terminal. Terminal visible: Yes.

**04 — `04_Sample_IO_Demo.png`**
- Run `python demo/sample_io_demo.py`.
- Show: all 8 input/output pairs (split into `04b_...` if it doesn't fit one screen).
- Window: maximized terminal. Terminal visible: Yes.

### Tests

**05 — `05_Test_Results.png`**
- Run `pytest tests/ -v`.
- Show: full pass list ending in `36 passed`.
- Window: maximized terminal. Terminal visible: Yes.

### Notebook

**06 — `06_Evaluation_Notebook_Sweep.png`**
- Open `notebooks/02_evaluation.ipynb`, scroll to the threshold-sweep table (Section 5).
- Show: full metrics table (matcher_name, threshold, accuracy, precision, recall, f1).
- Window: maximized. Terminal visible: No.

**07 — `07_Evaluation_Notebook_Chart.png`**
- Same notebook, Section 6 — accuracy/F1 vs. threshold chart.
- Show: both panels, with the "chosen default (0.25)" reference line visible.
- Window: maximized. Terminal visible: No.

### Swagger / API

**08 — `08_FastAPI_Swagger_Overview.png`**
- `uvicorn api.main:app --reload`, then browser → `http://127.0.0.1:8000/docs`.
- Show: collapsed endpoint list — `/`, `/health`, `/faq-count`, `/chat`.
- Window: maximized browser. Terminal visible: No.

**09 — `09_Swagger_Chat_Success.png`**
- `POST /chat` → Try it out → `{"message": "What is SafeX Solutions?"}` → Execute.
- Show: 200 response, `"matched": true`, `"matched_faq_id": "FAQ_001"`.
- Window: maximized browser. Terminal visible: No.

**10 — `10_Swagger_Chat_Fallback.png`**
- `POST /chat` → `{"message": "asdkj random gibberish message xyz"}`.
- Show: 200 response, `"matched": false`.
- Window: maximized browser. Terminal visible: No.

**11 — `11_Swagger_Validation_Error.png`**
- `POST /chat` → `{"message": ""}`.
- Show: 422 response, `{"error": "validation_error", ...}`.
- Window: maximized browser. Terminal visible: No.

### Logging

**12 — `12_Query_Logs_CSV.png`**
- Open `data/logs/query_logs.csv` (capture *after* #03/#04/#09–#11 so it has real rows).
- Show: headers + logged rows, including at least one `fallback=True`.
- Window: maximized. Terminal visible: No.

### GitHub (repository is live — capture any time now)

**13 — `13_GitHub_Repository_Root.png`**
- Open `https://github.com/mraza24/SafeX_WhatsApp_AutoReply_Engine` in a browser.
- Show: the repo header (name, public badge, description if set), the file/folder listing, and the top of the rendered README (title + badges).
- Window: maximized browser. Terminal visible: No.

**14 — `14_GitHub_README_Architecture.png`**
- On the same repo page, scroll the README down to the **Architecture** section.
- Show: the rendered Mermaid flowchart diagram — proves GitHub renders your documentation correctly, not just that it exists.
- Window: maximized browser. Terminal visible: No.

---

## Suggested capture order

1. `01` → 2. `02` → 3. `03`, `04` (seeds the query log) → 4. `05` → 5. `06`, `07` → 6. `08`–`11` (uvicorn running) → 7. `12` (now has real rows) → 8. `13`, `14` (GitHub, live now).

All 14 can be captured in a single session today — nothing is blocked anymore.
