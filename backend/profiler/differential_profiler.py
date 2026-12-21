import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROFILE_DIR = PROJECT_ROOT / "profiles"


def generate_differential_flamegraph(
    pid: int,
    baseline_name: str = "baseline.bin",
    output_name: str = "differential.html",
    duration: int = 15
) -> dict:

    if pid <= 0:
        raise ValueError("PID must be positive")

    if duration <= 0:
        raise ValueError("Duration must be positive")

    if Path(baseline_name).name != baseline_name:
        raise ValueError("Invalid baseline filename")

    if Path(output_name).name != output_name:
        raise ValueError("Invalid output filename")

    baseline = PROFILE_DIR / baseline_name
    output = PROFILE_DIR / output_name

    if not baseline.is_file():
        raise FileNotFoundError("Baseline profile not found")

    python_exe = PROJECT_ROOT / ".venv315" / "Scripts" / "python.exe"

    command = [
        str(python_exe),
        "-m", "profiling.sampling",
        "attach",
        "--duration", str(duration),
        "--diff-flamegraph", str(baseline),
        "-o", str(output),
        str(pid)
    ]

    try:
        result = subprocess.run(
            command,
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            timeout=duration + 60
        )
    except subprocess.TimeoutExpired:
        raise RuntimeError("Differential profiling timed out")

    if result.returncode != 0:
        raise RuntimeError(result.stderr or result.stdout)

    if not output.is_file():
        raise RuntimeError("Differential flamegraph was not generated")

    return {
        "status": "success",
        "pid": pid,
        "baseline": baseline.name,
        "report": output.name,
        "report_path": str(output),
        "message": "Differential flamegraph generated successfully"
    }