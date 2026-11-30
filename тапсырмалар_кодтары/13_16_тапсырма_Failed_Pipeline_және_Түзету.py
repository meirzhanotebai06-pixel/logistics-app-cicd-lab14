import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "есептер_мен_нәтижелер"
sys.path.insert(0, str(BASE_DIR))

from ci_engine.pipeline_runner import execute_pipeline

# Тапсырма 13, 14, 15, 16: Әдейі қате жасау (Run #2 FAILED), түзету және қайта іске қосу (Run #3 SUCCESS)
def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    run2_fail = execute_pipeline(run_label="Run #2 — Intentional Defect (Express Tariff Bug)", intentional_bug=True)
    (REPORTS_DIR / "13_14_тапсырма_Run2_failed_pipeline.json").write_text(
        json.dumps(run2_fail, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    run3_fixed = execute_pipeline(run_label="Run #3 — Hotfix Verified & Deployed", intentional_bug=False)
    (REPORTS_DIR / "15_16_тапсырма_Run3_түзетілген_pipeline.json").write_text(
        json.dumps(run3_fixed, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Run #2: {run2_fail['overall_status']} (Failed tests: {run2_fail['quality_gate']['failed_tests']})")
    print(f"Run #3: {run3_fixed['overall_status']} (Failed tests: {run3_fixed['quality_gate']['failed_tests']})")


if __name__ == "__main__":
    main()
