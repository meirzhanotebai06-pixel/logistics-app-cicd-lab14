import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
VENV_PY = "/Users/market/Desktop/4 курс /АИиО/лабка/№6 ЛАБ/.venv/bin/python"

# Тапсырма 7, 8, 9, 10: Build, Test, Static Analysis және Coverage кезеңдерін жеке тексеру
def main() -> None:
    r_build = subprocess.run([VENV_PY, "-m", "compileall", "-q", "logistics_cicd", "tests"], cwd=str(BASE_DIR))
    print(f"Build Stage exit={r_build.returncode}")
    r_cov = subprocess.run(
        [VENV_PY, "-m", "pytest", "--cov=logistics_cicd", "--cov-report=term-missing", "-q"],
        cwd=str(BASE_DIR),
        capture_output=True,
        text=True,
    )
    print(r_cov.stdout)


if __name__ == "__main__":
    main()
