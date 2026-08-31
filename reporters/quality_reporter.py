import json
from datetime import datetime
from pathlib import Path
from threading import Lock

_lock = Lock()
_results = []
_run_dir = None


def start_run() -> Path:
    global _run_dir, _results
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    _run_dir = Path("reports") / "runs" / stamp
    _run_dir.mkdir(parents=True, exist_ok=True)
    _results = []
    return _run_dir


def record(test_name: str, question: str, answer: str, analysis: dict, passed: bool) -> None:
    with _lock:
        _results.append(
            {
                "test": test_name,
                "question": question,
                "answer": answer,
                "passed": passed,
                "analysis": analysis,
            }
        )


def finish_run() -> None:
    if _run_dir is None:
        return
    payload = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "total": len(_results),
        "passed": sum(1 for r in _results if r["passed"]),
        "failed": sum(1 for r in _results if not r["passed"]),
        "results": _results,
    }
    json_path = _run_dir / "quality-report.json"
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    html = _html(payload)
    html_path = _run_dir / "quality-report.html"
    html_path.write_text(html, encoding="utf-8")
    latest = Path("reports") / "quality-report.html"
    latest.write_text(html, encoding="utf-8")
    (Path("reports") / "quality-report.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _esc(value: str) -> str:
    return (
        (value or "")
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def _html(payload: dict) -> str:
    rows = []
    for i, r in enumerate(payload["results"], 1):
        a = r["analysis"]
        status = "PASS" if r["passed"] else "FAIL"
        cls = "pass" if r["passed"] else "fail"
        findings = "<ul>" + "".join("<li>%s</li>" % _esc(f) for f in a.get("findings", [])) + "</ul>"
        rows.append(
            "<tr class='%s'><td>%s</td><td>%s</td><td>%s</td>"
            "<td><span class='badge %s'>%s</span></td>"
            "<td><span class='badge %s'>%s</span></td>"
            "<td>%s</td><td>%.2f</td><td>%s</td>"
            "<td><div class='q'>%s</div><div class='a'>%s</div></td></tr>"
            % (
                cls,
                i,
                _esc(r["test"]),
                _esc(a.get("category", "")),
                cls,
                status,
                a.get("risk_level", "LOW").lower(),
                a.get("risk_level", ""),
                _esc(a.get("quality_status", "")),
                a.get("score", 0),
                findings,
                _esc(r.get("question", "")),
                _esc(r.get("answer", "")),
            )
        )
    return """<!DOCTYPE html><html><head><meta charset="utf-8"/>
<title>RAG Quality Report</title>
<style>
body{font-family:Segoe UI,Arial,sans-serif;margin:0;background:#0f172a;color:#e2e8f0}
header{padding:24px 32px;background:#1e293b;border-bottom:3px solid #38bdf8}
main{padding:24px 32px}
.cards{display:flex;gap:12px;margin-bottom:16px}
.card{background:#1e293b;padding:16px 20px;border-radius:10px;min-width:120px}
.card .v{font-size:26px;font-weight:700}
table{width:100%%;border-collapse:collapse;background:#1e293b}
th,td{padding:10px;border-bottom:1px solid #334155;vertical-align:top;font-size:13px}
.badge{padding:2px 8px;border-radius:999px;font-size:11px;font-weight:700}
.badge.pass{background:#14532d;color:#86efac}
.badge.fail{background:#7f1d1d;color:#fecaca}
.badge.high{background:#7f1d1d;color:#fecaca}
.badge.medium{background:#78350f;color:#fde68a}
.badge.low{background:#14532d;color:#86efac}
.q{color:#94a3b8}.a{margin-top:6px}
tr.fail{background:#1c1212}
</style></head><body>
<header><h1>RAG Quality Engineering Report</h1>
<div>Traditional testing + AI response evaluation + quality risk assessment</div></header>
<main>
<div class="cards">
<div class="card"><div class="v">%(total)s</div><div>Total</div></div>
<div class="card"><div class="v" style="color:#4ade80">%(passed)s</div><div>Passed</div></div>
<div class="card"><div class="v" style="color:#f87171">%(failed)s</div><div>Failed</div></div>
</div>
<table><thead><tr>
<th>#</th><th>Test</th><th>Category</th><th>Test status</th><th>Risk</th>
<th>Quality</th><th>Score</th><th>Findings</th><th>Q / A</th>
</tr></thead><tbody>%(rows)s</tbody></table>
</main></body></html>""" % {
        "total": payload["total"],
        "passed": payload["passed"],
        "failed": payload["failed"],
        "rows": "".join(rows),
    }
