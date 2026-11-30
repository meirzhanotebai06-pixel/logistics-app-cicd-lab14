import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "есептер_мен_нәтижелер"
sys.path.insert(0, str(BASE_DIR))

from ci_engine.pipeline_runner import execute_pipeline

# Тапсырма 11, 12: Бастапқы Pipeline іске қосу (Run #1) және нәтижесін зерттеу
def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    run1 = execute_pipeline(run_label="Run #1 — Initial Clean Commit", intentional_bug=False)
    out = REPORTS_DIR / "11_12_тапсырма_Run1_бастапқы_pipeline.json"
    out.write_text(json.dumps(run1, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Run #1 Status: {run1['overall_status']} | Coverage: {run1['quality_gate']['coverage_percent']}%")


if __name__ == "__main__":
    main()
