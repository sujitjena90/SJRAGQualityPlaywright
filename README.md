# SJ RAG Quality Engineering Framework (Python + Playwright)

Traditional UI testing + AI response evaluation + quality risk assessment.

This is a **Python Playwright** project (not Node.js). It mirrors the RAG Quality diagram:

1. User question → RAG application → AI response  
2. Playwright drives the chat UI (Page Object Model)  
3. Response evaluator scores groundedness, hallucination, context, consistency, behavior  
4. Quality analyzer assigns **PASS/FAIL**, **risk HIGH/MEDIUM/LOW**  
5. Custom HTML + JSON quality report

## What you get

| Diagram block | Implementation |
|---------------|----------------|
| Playwright automation | `pages/chat_page.py` |
| Grounded response | `tests/test_01_grounded_response.py` |
| Unrelated / hallucination | `tests/test_02_hallucination.py` |
| Context retention | `tests/test_03_context_retention.py` |
| Response consistency | `tests/test_04_response_consistency.py` |
| Context reset | `tests/test_05_context_reset.py` |
| Ambiguous questions | `tests/test_06_ambiguous.py` |
| Complex input | `tests/test_07_complex_input.py` |
| Keyword / consistency / context / behavior | `evaluators/response_evaluator.py` |
| Risk + findings | `evaluators/quality_analyzer.py` |
| Quality report | `reports/quality-report.html` + `.json` |

A local demo RAG chat (`demo-rag/`) is included so you can run immediately. Point `RAG_URL` at your real assistant when ready.

**Full how-to (setup, locators, new cases, reports):** see [USER_MANUAL.md](USER_MANUAL.md).

## Setup

```powershell
cd "C:\Users\sjena2\OT project1\SJRAGQualityPlaywright"
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

## Run

```powershell
# headed, bundled demo RAG
pytest

# smoke only
pytest -m smoke

# headless (Jenkins)
$env:HEADLESS="true"; pytest
```

Use your own RAG UI:

```powershell
$env:RAG_URL="https://your-rag-app.example/"
pytest
```

Update selectors in `pages/chat_page.py` and expected facts in `testdata/rag_cases.json`.

## Reports

After each run:

- `reports/quality-report.html` — management quality report (latest)
- `reports/quality-report.json` — machine-readable findings
- `reports/runs/<timestamp>/` — non-overwriting history

Demo knowledge (HelioCart): founded 2019, HQ Bhubaneswar, CEO Sujit Jena, support 8am–10pm IST, 7-day returns, 45-minute delivery.
