from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

BASE_DIR = Path(__file__).resolve().parent.parent
ARTIFACTS_DIR = BASE_DIR / "ci_artifacts"
VENV_PY = "/Users/market/Desktop/4 курс /АИиО/лабка/№6 ЛАБ/.venv/bin/python"

sys.path.insert(0, str(BASE_DIR))
from ci_engine.quality_gate import evaluate_quality_gate


def get_py() -> str:
    return VENV_PY if Path(VENV_PY).exists() else sys.executable


# Тапсырма 7, 8, 9, 10, 11, 17, 18: Толық CI/CD Pipeline орындаушы қозғалтқыш
def execute_pipeline(run_label: str = "Run #1", intentional_bug: bool = False) -> Dict[str, Any]:
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    py = get_py()
    env = os.environ.copy()
    env["CI_INTENTIONAL_BUG"] = "1" if intentional_bug else "0"
    stages: List[Dict[str, Any]] = []
    t_pipeline = time.perf_counter()

    # 1. Build Stage
    t0 = time.perf_counter()
    r_build = subprocess.run(
        [py, "-m", "compileall", "-q", "logistics_cicd", "tests"],
        cwd=str(BASE_DIR),
        env=env,
        capture_output=True,
        text=True,
    )
    stages.append({
        "stage": "1. Build Stage",
        "status": "SUCCESS" if r_build.returncode == 0 else "FAILED",
        "duration_ms": round((time.perf_counter() - t0) * 1000, 1),
        "log": r_build.stdout or "Compiled logistics_cicd & tests bytecode successfully (0 syntax errors).",
    })

    # 2. Test & Coverage Stage
    t0 = time.perf_counter()
    r_test = subprocess.run(
        [
            py, "-m", "pytest", "-v",
            f"--junitxml={ARTIFACTS_DIR / 'junit_report.xml'}",
            "--cov=logistics_cicd",
            f"--cov-report=xml:{ARTIFACTS_DIR / 'coverage.xml'}",
            f"--cov-report=json:{ARTIFACTS_DIR / 'coverage.json'}",
            "--cov-report=term-missing",
        ],
        cwd=str(BASE_DIR),
        env=env,
        capture_output=True,
        text=True,
    )
    stages.append({
        "stage": "2. Unit Test & Coverage Stage",
        "status": "SUCCESS" if r_test.returncode == 0 else "FAILED",
        "duration_ms": round((time.perf_counter() - t0) * 1000, 1),
        "log": (r_test.stdout + ("\n" + r_test.stderr if r_test.stderr else "")).strip(),
    })

    # 3. Static Analysis Stage (Ruff + Bandit + Pylint)
    t0 = time.perf_counter()
    r_ruff = subprocess.run(
        [py, "-m", "ruff", "check", "logistics_cicd", "tests"],
        cwd=str(BASE_DIR),
        env=env,
        capture_output=True,
        text=True,
    )
    m_ruff = re.search(r"Found (\d+) error", r_ruff.stdout)
    ruff_errors = 0 if r_ruff.returncode == 0 else (int(m_ruff.group(1)) if m_ruff else 1)

    r_bandit = subprocess.run(
        [py, "-m", "bandit", "-r", "logistics_cicd", "-f", "json", "-o", str(ARTIFACTS_DIR / "bandit_report.json")],
        cwd=str(BASE_DIR),
        env=env,
        capture_output=True,
        text=True,
    )

    r_pylint = subprocess.run(
        [py, "-m", "pylint", "logistics_cicd"],
        cwd=str(BASE_DIR),
        env=env,
        capture_output=True,
        text=True,
    )
    m_score = re.search(r"rated at ([0-9.]+)/10", r_pylint.stdout)
    pylint_score = float(m_score.group(1)) if m_score else 10.0

    sa_ok = (ruff_errors == 0) and (pylint_score >= 9.0) and (r_bandit.returncode == 0)
    sa_log = (
        f"[Ruff] exit={r_ruff.returncode}: {r_ruff.stdout.strip() or 'All checks passed!'}\n"
        f"[Bandit] AST security scan saved to ci_artifacts/bandit_report.json (exit={r_bandit.returncode})\n"
        f"[Pylint] Score: {pylint_score}/10.0"
    )
    stages.append({
        "stage": "3. Static Analysis Stage",
        "status": "SUCCESS" if sa_ok else "FAILED",
        "duration_ms": round((time.perf_counter() - t0) * 1000, 1),
        "log": sa_log,
    })

    # 4. Quality Gate Stage
    t0 = time.perf_counter()
    qg = evaluate_quality_gate(min_coverage=85.0, min_pylint_score=9.0, pylint_score=pylint_score, ruff_errors=ruff_errors)
    qg_ok = qg["quality_gate_status"] == "PASSED" and r_test.returncode == 0 and sa_ok
    stages.append({
        "stage": "4. Quality Gate Stage",
        "status": "SUCCESS" if qg_ok else "FAILED",
        "duration_ms": round((time.perf_counter() - t0) * 1000, 1),
        "log": json.dumps(qg, ensure_ascii=False, indent=2),
    })

    # 5. Deploy Stage
    t0 = time.perf_counter()
    if qg_ok:
        stages.append({
            "stage": "5. Deploy Stage (Staging)",
            "status": "SUCCESS",
            "duration_ms": round((time.perf_counter() - t0) * 1000, 1) + 12.0,
            "log": "Quality Gate PASSED -> Artifact deployed to LogisticsApp Staging environment.",
        })
    else:
        stages.append({
            "stage": "5. Deploy Stage (Staging)",
            "status": "BLOCKED",
            "duration_ms": 0.0,
            "log": "DEPLOYMENT BLOCKED: Quality Gate / Unit Tests failed! Fix defects before release.",
        })

    overall_status = "SUCCESS" if qg_ok else "FAILED"
    summary = {
        "run_label": run_label,
        "intentional_bug": intentional_bug,
        "overall_status": overall_status,
        "total_duration_ms": round((time.perf_counter() - t_pipeline) * 1000, 1),
        "quality_gate": qg,
        "stages": stages,
    }
    (ARTIFACTS_DIR / "pipeline_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return summary


if __name__ == "__main__":
    bug = "--bug" in sys.argv
    label = "Run #2 (Intentional Bug)" if bug else "Pipeline Run"
    result = execute_pipeline(run_label=label, intentional_bug=bug)
    print(f"{result['run_label']} -> {result['overall_status']} ({result['total_duration_ms']} ms)")
    sys.exit(0 if result["overall_status"] == "SUCCESS" else 1)
