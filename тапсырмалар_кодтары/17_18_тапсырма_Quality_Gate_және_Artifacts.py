import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ARTIFACTS_DIR = BASE_DIR / "ci_artifacts"

# Тапсырма 17, 18: Quality Gate есебі мен сақталған Test Artifact тізімін тексеру
def main() -> None:
    artifacts = sorted(p.name for p in ARTIFACTS_DIR.glob("*") if p.is_file())
    qg = json.loads((ARTIFACTS_DIR / "quality_gate_report.json").read_text(encoding="utf-8"))
    print("Saved CI Artifacts:", artifacts)
    print("Quality Gate Status:", qg["quality_gate_status"])


if __name__ == "__main__":
    main()
