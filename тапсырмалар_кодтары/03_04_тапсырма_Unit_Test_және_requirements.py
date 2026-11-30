import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
VENV_PY = "/Users/market/Desktop/4 курс /АИиО/лабка/№6 ЛАБ/.venv/bin/python"

# Тапсырма 3, 4: Unit тесттерді және requirements.txt тәуелділіктерін тексеру
def main() -> None:
    req = (BASE_DIR / "requirements.txt").read_text(encoding="utf-8")
    print("=== requirements.txt ===\n" + req.strip())
    res = subprocess.run([VENV_PY, "-m", "pytest", "-v"], cwd=str(BASE_DIR), capture_output=True, text=True)
    print(res.stdout)


if __name__ == "__main__":
    main()
