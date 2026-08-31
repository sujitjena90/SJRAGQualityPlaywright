from evaluators.quality_analyzer import analyze
from evaluators.response_evaluator import evaluate
from reporters.quality_reporter import record


def assert_quality(test_name, category, question, answer, **kwargs):
    checks = evaluate(answer, **kwargs)
    analysis = analyze(checks, category)
    passed = analysis["quality_status"] != "FAIL"
    record(test_name, question, answer, analysis, passed)
    assert passed, "%s failed (%s / risk %s): %s" % (
        test_name,
        analysis["quality_status"],
        analysis["risk_level"],
        analysis["failed_checks"],
    )
    return analysis
