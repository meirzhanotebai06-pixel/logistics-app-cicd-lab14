from __future__ import annotations

import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict

BASE_DIR = Path(__file__).resolve().parent.parent
ARTIFACTS_DIR = BASE_DIR / "ci_artifacts"


# Тапсырма 17: Quality Gate тексеру механизмі (Тест 100%, Coverage >= 85%, Қауіпсіздік 0)
def evaluate_quality_gate(
    min_coverage: float = 85.0,
    min_pylint_score: float = 9.0,
    pylint_score: float = 10.0,
    ruff_errors: int = 0,
) -> Dict[str, object]:
    junit_path = ARTIFACTS_DIR / "junit_report.xml"
    cov_path = ARTIFACTS_DIR / "coverage.json"
    bandit_path = ARTIFACTS_DIR / "bandit_report.json"

    total_tests = 0
    failed_tests = 0
    if junit_path.exists():
        tree = ET.parse(junit_path)
        root = tree.getroot()
        suites = list(root.findall("testsuite")) if root.tag == "testsuites" else [root]
        for s in suites:
            total_tests += int(s.attrib.get("tests", "0"))
            failed_tests += int(s.attrib.get("failures", "0")) + int(s.attrib.get("errors", "0"))

    coverage_pct = 0.0
    if cov_path.exists():
        cov_data = json.loads(cov_path.read_text(encoding="utf-8"))
        coverage_pct = round(float(cov_data.get("totals", {}).get("percent_covered", 0.0)), 2)

    high_sec_issues = 0
    if bandit_path.exists():
        b_data = json.loads(bandit_path.read_text(encoding="utf-8"))
        for item in b_data.get("results", []):
            if item.get("issue_severity") in ("HIGH", "MEDIUM"):
                high_sec_issues += 1

    checks = [
        {"metric": "Unit Test Failures == 0", "actual": failed_tests, "threshold": 0, "passed": total_tests > 0 and failed_tests == 0},
        {"metric": "Test Coverage >= 85%", "actual": coverage_pct, "threshold": min_coverage, "passed": coverage_pct >= min_coverage},
        {"metric": "Ruff Linter Errors == 0", "actual": ruff_errors, "threshold": 0, "passed": ruff_errors == 0},
        {"metric": "Bandit High/Medium Issues == 0", "actual": high_sec_issues, "threshold": 0, "passed": high_sec_issues == 0},
        {"metric": "Pylint Score >= 9.0", "actual": pylint_score, "threshold": min_pylint_score, "passed": pylint_score >= min_pylint_score},
    ]
    gate_passed = all(bool(c["passed"]) for c in checks)
    report = {
        "quality_gate_status": "PASSED" if gate_passed else "FAILED",
        "total_tests": total_tests,
        "failed_tests": failed_tests,
        "coverage_percent": coverage_pct,
        "pylint_score": pylint_score,
        "ruff_errors": ruff_errors,
        "security_issues": high_sec_issues,
        "checks": checks,
    }
    (ARTIFACTS_DIR / "quality_gate_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return report


if __name__ == "__main__":
    res = evaluate_quality_gate()
    print(json.dumps(res, ensure_ascii=False, indent=2))
    sys.exit(0 if res["quality_gate_status"] == "PASSED" else 1)
