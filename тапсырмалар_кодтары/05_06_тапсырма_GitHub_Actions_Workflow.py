from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
WF_PATH = BASE_DIR / ".github" / "workflows" / "ci_cd_pipeline.yml"

# Тапсырма 5, 6: GitHub Actions платформасы және Workflow файлын тексеру
def main() -> None:
    text = WF_PATH.read_text(encoding="utf-8")
    print(f"Workflow file verified: {WF_PATH} ({len(text.splitlines())} lines)")
    for line in text.splitlines():
        if line.strip().startswith("name:") or line.endswith("Stage") or "Quality Gate" in line:
            print(" ", line)


if __name__ == "__main__":
    main()
