
import subprocess
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
PYTHON_EXE = PROJECT_ROOT / ".venv315" / "Scripts" / "python.exe"


def capture_thread_dump(pid: int) -> dict:

    if pid <= 0:
        raise ValueError("PID must be a positive integer")

    if not PYTHON_EXE.is_file():
        raise FileNotFoundError("Python executable not found")

    command = [
        str(PYTHON_EXE),
        "-m",
        "profiling.sampling",
        "dump",
        "--all-threads",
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
        raise RuntimeError("Thread dump timed out")

    if result.returncode != 0:
        raise RuntimeError(
            result.stderr or result.stdout or "Thread dump failed"
        )

    return {
        "status": "success",
        "pid": pid,
        "thread_dump": result.stdout,
        "message": "Thread dump captured successfully"
    }
