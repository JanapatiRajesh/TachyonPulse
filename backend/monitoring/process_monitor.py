
import psutil
from datetime import datetime


def get_process_snapshot(pid: int) -> dict:
    """
    Collect performance information from a running process.
    Compatible with Windows.
    """

    if pid <= 0:
        raise ValueError("PID must be a positive integer")

    try:
        process = psutil.Process(pid)

        # Initialize CPU measurement
        process.cpu_percent(interval=None)

        # Collect process information
        cpu_usage = process.cpu_percent(interval=0.2)

        with process.oneshot():
            memory = process.memory_info()
            thread_count = process.num_threads()
            process_status = process.status()
            process_name = process.name()
            created_time = process.create_time()

        return {
            "pid": pid,
            "process_name": process_name,
            "cpu_percent": cpu_usage,
            "memory_mb": round(memory.rss / (1024 * 1024), 2),
            "thread_count": thread_count,
            "status": process_status,
            "created_at": datetime.fromtimestamp(
                created_time
            ).isoformat(),
            "captured_at": datetime.now().isoformat(),
            "platform": "Windows"
        }

    except psutil.NoSuchProcess:
        raise ValueError(f"Process with PID {pid} does not exist")

    except psutil.AccessDenied:
        raise PermissionError(
            f"Access denied while monitoring PID {pid}"
        )

    except psutil.ZombieProcess:
        raise ValueError(f"Process with PID {pid} is unavailable")
