import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Тапсырма 1, 2: Git репозиторийін және локалды origin-ді тексеру / жүктеу
def main() -> None:
    status = subprocess.run(["git", "status", "-sb"], cwd=str(BASE_DIR), capture_output=True, text=True)
    log = subprocess.run(["git", "log", "--oneline", "-n", "5"], cwd=str(BASE_DIR), capture_output=True, text=True)
    remote = subprocess.run(["git", "remote", "-v"], cwd=str(BASE_DIR), capture_output=True, text=True)
    print("=== GIT REMOTE ===\n" + remote.stdout.strip())
    print("=== GIT STATUS ===\n" + status.stdout.strip())
    print("=== GIT LOG ===\n" + log.stdout.strip())


if __name__ == "__main__":
    main()
