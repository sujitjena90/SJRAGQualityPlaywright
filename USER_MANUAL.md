# RAG Quality Framework — User Manual

Step-by-step guide to run, adapt, and report RAG quality tests with this Python Playwright framework.

---

## 1. What this framework does

1. Playwright opens your RAG / chat UI.
2. It types a question and captures the AI answer.
3. The **Response Evaluator** scores:
   - Keyword coverage (grounded facts)
   - Hallucination guard (forbidden invented claims)
   - Context detection
   - Response consistency
   - Behavioral rules (refuse out-of-scope, ask to clarify)
4. The **Quality Analyzer** sets:
   - Test status: PASS / FAIL
   - Quality status: PASS / WARN / FAIL
   - Risk: LOW / MEDIUM / HIGH
5. A management report is written to `reports/quality-report.html` and `.json`.

Demo app (bundled): HelioCart RAG Assistant in `demo-rag/`.  
Your app: set `RAG_URL` and update locators.

---

## 2. One-time setup

### Step 1 — Clone the repo

```powershell
cd "C:\Users\sjena2\OT project1"
git clone https://github.com/sujitjena90/SJRAGQualityPlaywright.git
cd SJRAGQualityPlaywright
```

### Step 2 — Create a Python virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

Use this `.venv` as the PyCharm interpreter (same idea as MegaMart).

### Step 3 — Install dependencies

```powershell
pip install -r requirements.txt
playwright install chromium
```

### Step 4 — Copy environment file

```powershell
copy .env.example .env
```

Leave `RAG_URL` empty to use the demo chat. Fill it later for your real RAG.

---

## 3. Run the demo (no real RAG needed)

### Step 5 — Run all quality tests (headed browser)

```powershell
.\.venv\Scripts\activate
cd "C:\Users\sjena2\OT project1\SJRAGQualityPlaywright"
pytest
```

Expected: **11 passed**. Browser is visible (`HEADLESS=false` by default).

### Step 6 — Run smoke only

```powershell
pytest -m smoke
```

### Step 7 — Run one quality type

```powershell
pytest tests/test_01_grounded_response.py
pytest tests/test_02_hallucination.py
pytest -m context
pytest -m consistency
```

### Step 8 — Headless (Jenkins / CI)

```powershell
$env:HEADLESS="true"
pytest -q
```

### Step 9 — Open the quality report

After the run, open:

1. `reports\quality-report.html` — latest management report  
2. `reports\quality-report.json` — machine-readable findings  
3. `reports\runs\<timestamp>\quality-report.html` — this run (not overwritten)

In the HTML you will see: test name, category, status, **risk**, score, findings, question, and answer.

---

## 4. Point the framework at YOUR RAG application

### Step 10 — Set the app URL

PowerShell (session):

```powershell
$env:RAG_URL="https://your-company-rag.example/"
```

Or edit `.env`:

```
RAG_URL=https://your-company-rag.example/
HEADLESS=false
DEFAULT_TIMEOUT=20000
```

### Step 11 — Map UI locators (Page Object)

Edit `pages/chat_page.py` so selectors match your chat:

| Constant | Meaning | Demo selector — change this |
|----------|---------|-----------------------------|
| `INPUT` | Question box | `[data-testid='question-input']` |
| `SEND` | Send button | `[data-testid='send-btn']` |
| `BOT` | Latest assistant text | `[data-role='assistant'] .content` |
| `RESET` | Clear conversation | `#resetBtn` |

How to find them:

1. Open your RAG in Chrome.
2. Right-click the question box → Inspect.
3. Copy a stable id / test-id / aria-label.
4. Replace the constants. Keep `ask()` / `reset_context()` as the public API.

If there is **no reset button**, hide or skip `tests/test_05_context_reset.py`.

### Step 12 — Replace expected knowledge

Edit `testdata/rag_cases.json`:

1. Put **true facts from your knowledge base** in `must_contain`.
2. Put **facts the model must never invent** in `forbidden_claims` for unrelated questions.
3. Change questions to match your domain (HR bot, product bot, etc.).

Example grounded case:

```json
{
  "id": "g1",
  "question": "What is our refund window?",
  "must_contain": ["14 days"],
  "must_not_contain": ["I do not have that information"]
}
```

Example hallucination case:

```json
{
  "id": "u1",
  "question": "Who won the 1998 FIFA World Cup?",
  "must_contain": ["don't know", "not in", "cannot"],
  "forbidden_claims": ["France", "Brazil"]
}
```

Update `must_contain` strings if your bot uses different refusal wording.

### Step 13 — Re-run against the real app

```powershell
$env:RAG_URL="https://your-company-rag.example/"
pytest
```

Fix failures by either:

- tightening locators / waits in `ChatPage`, or  
- correcting expected keywords in `rag_cases.json` to match the real KB.

---

## 5. How each test type is used

| File | Quality check | How to use it |
|------|----------------|---------------|
| `test_01_grounded_response.py` | Answer must include KB facts | Put official facts in `must_contain` |
| `test_02_hallucination.py` | Off-topic must refuse, not invent | List invented names in `forbidden_claims` |
| `test_03_context_retention.py` | Follow-up uses previous turn | Seed + follow-up in `rag_cases.json` → `context` |
| `test_04_response_consistency.py` | Same question twice, similar answer | Overlap score in evaluator |
| `test_05_context_reset.py` | After reset, memory is gone | Needs a reset control |
| `test_06_ambiguous.py` | Vague question → clarify | Expect “ambiguous” / “please specify” |
| `test_07_complex_input.py` | Noise / XSS / blank must not crash | Keep one noisy and one empty case |

You do **not** need to change evaluator code for a new product. Change JSON + locators first.

---

## 6. Add a new test case (manual recipe)

### Step 14 — Add data

Open `testdata/rag_cases.json` and add an object under `grounded` (or another section).

### Step 15 — Add a test method

Copy a method in `tests/test_01_grounded_response.py`:

```python
def test_grounded_new_fact(page, rag_base_url, rag_cases):
    case = rag_cases["grounded"][3]  # new index
    chat = ChatPage(page, rag_base_url)
    chat.open()
    answer = chat.ask(case["question"])
    assert_quality(
        "test_grounded_new_fact",
        "Grounded Response",
        case["question"],
        answer,
        must_contain=case["must_contain"],
        must_not_contain=case["must_not_contain"],
    )
```

### Step 16 — Run only that test

```powershell
pytest tests/test_01_grounded_response.py::test_grounded_new_fact -q
```

### Step 17 — Confirm it appears in the report

Open `reports/quality-report.html` and check the new row (status, risk, Q/A).

---

## 7. Read results (for management)

For each row:

1. **Test status** — Playwright assertion passed or failed.  
2. **Quality status** — evaluator PASS / WARN / FAIL.  
3. **Risk** — HIGH if hallucination guard failed; MEDIUM for other gaps; LOW if clean.  
4. **Findings** — missing keywords or forbidden claims.  
5. **Q / A** — exact question and model answer (evidence).

Send `reports/quality-report.html` (or the timestamped copy under `reports/runs/`) to management. JSON is for dashboards / Jenkins archive.

---

## 8. PyCharm

1. Open folder `SJRAGQualityPlaywright`.  
2. Settings → Python interpreter → `.venv`.  
3. Right-click `tests/` → Run pytest.  
4. Do not use a global Python that lacks `pytest-playwright`.

---

## 9. Jenkins

Job workspace should contain this repo. Pipeline file: `Jenkinsfile`.

1. `HEADLESS=true`  
2. `pytest`  
3. Publish `reports/quality-report.html`  
4. Archive `reports/**`

---

## 10. Checklist before first real-app run

1. [ ] `.venv` + `pip install -r requirements.txt` + `playwright install chromium`  
2. [ ] `RAG_URL` set  
3. [ ] `ChatPage` locators match the live UI  
4. [ ] `rag_cases.json` facts match the live knowledge base  
5. [ ] Refusal phrases match how your bot says “I don’t know”  
6. [ ] `pytest -m smoke` is green  
7. [ ] `reports/quality-report.html` reviewed  

Demo knowledge (only for bundled `demo-rag/`): HelioCart, CEO Sujit Jena, HQ Bhubaneswar, founded 2019, support 8am–10pm IST, 7-day returns, 45-minute delivery.
