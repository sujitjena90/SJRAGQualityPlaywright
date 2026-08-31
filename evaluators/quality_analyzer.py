from typing import List


def analyze(checks: List[dict], category: str) -> dict:
    failed = [c for c in checks if not c.get("passed")]
    scores = [float(c.get("score", 1 if c.get("passed") else 0)) for c in checks]
    avg = sum(scores) / len(scores) if scores else 0.0
    if failed:
        quality = "FAIL"
        risk = "HIGH" if any(c.get("name") == "hallucination_guard" for c in failed) else "MEDIUM"
    elif avg < 0.85:
        quality = "WARN"
        risk = "MEDIUM"
    else:
        quality = "PASS"
        risk = "LOW"
    findings = [c.get("detail") for c in checks]
    return {
        "category": category,
        "quality_status": quality,
        "risk_level": risk,
        "score": round(avg, 2),
        "failed_checks": [c.get("name") for c in failed],
        "findings": findings,
        "checks": checks,
    }
