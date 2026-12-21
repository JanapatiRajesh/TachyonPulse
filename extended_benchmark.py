
import time
import psutil
import requests
import csv
from datetime import datetime

BACKEND_PID = 5220
WORKLOAD_PID = 5408

API_URL = "http://127.0.0.1:8000"
DURATION = 30

backend = psutil.Process(BACKEND_PID)
workload = psutil.Process(WORKLOAD_PID)

results = []


def run_test(test_name, active_monitoring):

    print(f"\nStarting {test_name}...")
    
    backend.cpu_percent(None)
    workload.cpu_percent(None)

    for i in range(DURATION):

        if active_monitoring:
            try:
                response = requests.get(
                    f"{API_URL}/hung-process-prediction/{WORKLOAD_PID}",
                    timeout=5
                )
                response.raise_for_status()
            except requests.RequestException as error:
                print("API error:", error)

        time.sleep(1)

        try:
            backend_cpu = backend.cpu_percent(None)
            workload_cpu = workload.cpu_percent(None)

            backend_memory = (
                backend.memory_info().rss / (1024 * 1024)
            )

            workload_memory = (
                workload.memory_info().rss / (1024 * 1024)
            )

            results.append({
                "Timestamp": datetime.now().isoformat(),
                "Test": test_name,
                "Second": i + 1,
                "Backend_CPU": backend_cpu,
                "Workload_CPU": workload_cpu,
                "Backend_Memory_MB": round(backend_memory, 2),
                "Workload_Memory_MB": round(workload_memory, 2)
            })

            print(
                f"{test_name} | {i + 1}/{DURATION} | "
                f"Backend CPU: {backend_cpu:.2f}% | "
                f"Workload CPU: {workload_cpu:.2f}%"
            )

        except psutil.NoSuchProcess:
            print("A monitored process stopped!")
            return


print("TACHYONPULSE EXTENDED BENCHMARK")
print("=" * 45)

run_test("Baseline", False)

print("\nWaiting 5 seconds...")
time.sleep(5)

run_test("Active Monitoring", True)


# Save detailed results
with open("extended_benchmark_results.csv", "w", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)


# Print summary
print("\nEXTENDED BENCHMARK SUMMARY")
print("=" * 45)

for test_name in ["Baseline", "Active Monitoring"]:

    samples = [
        row for row in results
        if row["Test"] == test_name
    ]

    if not samples:
        continue

    print(f"\n{test_name}")

    for metric in [
        "Backend_CPU",
        "Workload_CPU",
        "Backend_Memory_MB",
        "Workload_Memory_MB"
    ]:

        values = [row[metric] for row in samples]

        print(
            f"{metric}: "
            f"Average={sum(values) / len(values):.2f}, "
            f"Maximum={max(values):.2f}"
        )

print("\nExtended benchmark completed!")
print("Results saved to extended_benchmark_results.csv")
