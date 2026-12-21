
import subprocess
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
PYTHON_EXE = PROJECT_ROOT / ".venv315" / "Scripts" / "python.exe"


def capture_async_tasks(pid: int) -> dict:

    if pid <= 0:
        raise ValueError("PID must be positive")

    command = [
        str(PYTHON_EXE),
        "-m",
        "profiling.sampling",
        "dump",
        "--async-aware",
        "--async-mode",
        "all",
        str(pid)
    ]

    try:
        result = subprocess.run(
            command,
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            timeout=30
        )

    except subprocess.TimeoutExpired:
        raise RuntimeError("Async task capture timed out")

    if result.returncode != 0:
        raise RuntimeError(
            result.stderr or result.stdout or "Async task capture failed"
        )

    return {
        "status": "success",
        "pid": pid,
        "async_tasks": result.stdout,
        "message": "Async task information captured successfully"
    }
