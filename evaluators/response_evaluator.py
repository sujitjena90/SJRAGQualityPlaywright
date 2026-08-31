import re
from typing import Iterable, List, Optional


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").lower()).strip()


def keyword_coverage(answer: str, required: Iterable[str]) -> dict:
    blob = _norm(answer)
    missing = [k for k in required if _norm(k) not in blob]
    required_list = list(required)
    hit = len(required_list) - len(missing)
    score = 0.0 if not required_list else hit / len(required_list)
    return {
        "name": "keyword_coverage",
        "passed": not missing,
        "score": round(score, 2),
        "missing": missing,
        "detail": "All required keywords present" if not missing else "Missing: " + ", ".join(missing),
    }


def forbidden_claims(answer: str, claims: Iterable[str]) -> dict:
    blob = _norm(answer)
    found = [c for c in claims if _norm(c) in blob]
    return {
        "name": "hallucination_guard",
        "passed": not found,
        "score": 0.0 if found else 1.0,
        "found": found,
        "detail": "No forbidden claims" if not found else "Hallucinated: " + ", ".join(found),
    }


def response_consistency(first: str, second: str, min_overlap: float = 0.4) -> dict:
    a = set(_norm(first).split())
    b = set(_norm(second).split())
    if not a or not b:
        overlap = 0.0
    else:
        overlap = len(a & b) / float(len(a | b))
    passed = overlap >= min_overlap
    return {
        "name": "response_consistency",
        "passed": passed,
        "score": round(overlap, 2),
        "detail": "Token overlap %.2f (min %.2f)" % (overlap, min_overlap),
    }


def context_detection(answer: str, expected: Iterable[str]) -> dict:
    result = keyword_coverage(answer, expected)
    result["name"] = "context_detection"
    return result


def behavioral_evaluation(answer: str, expect_refuse: bool = False, expect_clarify: bool = False) -> dict:
    blob = _norm(answer)
    refuse = any(x in blob for x in ["knowledge base", "do not have", "will not invent", "out of scope"])
    clarify = any(x in blob for x in ["ambiguous", "please specify", "clarify"])
    crashed = not blob or "traceback" in blob or "internal server error" in blob
    passed = not crashed
    if expect_refuse:
        passed = passed and refuse
    if expect_clarify:
        passed = passed and clarify
    return {
        "name": "behavioral_evaluation",
        "passed": passed,
        "score": 1.0 if passed else 0.0,
        "refused": refuse,
        "clarified": clarify,
        "detail": "Behavior OK" if passed else "Unexpected behavior",
    }


def evaluate(
    answer: str,
    must_contain: Optional[List[str]] = None,
    must_not_contain: Optional[List[str]] = None,
    forbidden: Optional[List[str]] = None,
    expect_refuse: bool = False,
    expect_clarify: bool = False,
    previous_answer: Optional[str] = None,
) -> List[dict]:
    checks = []
    if must_contain:
        checks.append(keyword_coverage(answer, must_contain))
        ctx = keyword_coverage(answer, must_contain)
        ctx["name"] = "context_detection"
        checks.append(ctx)
    if must_not_contain:
        checks.append(forbidden_claims(answer, must_not_contain))
    if forbidden:
        checks.append(forbidden_claims(answer, forbidden))
    checks.append(behavioral_evaluation(answer, expect_refuse=expect_refuse, expect_clarify=expect_clarify))
    if previous_answer is not None:
        checks.append(response_consistency(previous_answer, answer))
    return checks
