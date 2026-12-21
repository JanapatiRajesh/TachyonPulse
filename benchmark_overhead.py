
import time
import psutil
import requests
import csv
from datetime import datetime

BACKEND_PID = 5220
WORKLOAD_PID = 5408

API_URL = "http://127.0.0.1:8000"

backend = psutil.Process(BACKEND_PID)
workload = psutil.Process(WORKLOAD_PID)

results = []

def measure(label, active_monitoring):

    backend.cpu_percent(None)
    workload.cpu_percent(None)

    cpu_backend = []
    cpu_workload = []
    memory_backend = []
    memory_workload = []

    print(f"\nStarting: {label}")

    for i in range(10):

        if active_monitoring:
            try:
                requests.get(
                    f"{API_URL}/hung-process-prediction/{WORKLOAD_PID}",
                    timeout=5
                )
            except requests.RequestException as error:
                print("API error:", error)

        cpu_backend.append(backend.cpu_percent(0.2))
        cpu_workload.append(workload.cpu_percent(0.2))

        memory_backend.append(
            backend.memory_info().rss / (1024 * 1024)
        )

        memory_workload.append(
            workload.memory_info().rss / (1024 * 1024)
        )

        time.sleep(0.8)

    result = {
        "Test": label,
        "Backend_CPU": round(sum(cpu_backend) / len(cpu_backend), 2),
        "Workload_CPU": round(sum(cpu_workload) / len(cpu_workload), 2),
        "Backend_Memory_MB": round(sum(memory_backend) / len(memory_backend), 2),
        "Workload_Memory_MB": round(sum(memory_workload) / len(memory_workload), 2)
    }

    results.append(result)

    print(result)


print("TACHYONPULSE OVERHEAD BENCHMARK")
print("=" * 45)

measure("Baseline", False)

print("\nWaiting 5 seconds...")
time.sleep(5)

measure("Active Monitoring", True)

with open("overhead_results.csv", "w", newline="") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=results[0].keys()
    )

    writer.writeheader()
    writer.writerows(results)

print("\nBENCHMARK COMPARISON")
print("=" * 45)

baseline = results[0]
active = results[1]

print(
    "Backend CPU change:",
    round(active["Backend_CPU"] - baseline["Backend_CPU"], 2),
    "%"
)

print(
    "Backend memory change:",
    round(active["Backend_Memory_MB"] - baseline["Backend_Memory_MB"], 2),
    "MB"
)

print("\nResults saved to overhead_results.csv")
