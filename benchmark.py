
import time
import psutil
import csv
from datetime import datetime

BACKEND_PID = 5220
WORKLOAD_PID = 5408

processes = {
    "Backend": psutil.Process(BACKEND_PID),
    "Workload": psutil.Process(WORKLOAD_PID)
}

print("TachyonPulse Performance Benchmark")
print("===================================")

with open("benchmark_results.csv", "w", newline="") as file:

    writer = csv.writer(file)

    writer.writerow([
        "Timestamp",
        "Process",
        "CPU_Percent",
        "Memory_MB"
    ])

    for process_name, process in processes.items():

        process.cpu_percent(interval=None)

    for i in range(10):

        for process_name, process in processes.items():

            try:
                cpu = process.cpu_percent(interval=0.2)
                memory = process.memory_info().rss / (1024 * 1024)

                writer.writerow([
                    datetime.now().isoformat(),
                    process_name,
                    cpu,
                    round(memory, 2)
                ])

                print(
                    f"{process_name}: "
                    f"CPU={cpu}% | "
                    f"Memory={memory:.2f} MB"
                )

            except psutil.NoSuchProcess:
                print(f"{process_name} process stopped")

        time.sleep(1)

print("\nBenchmark completed!")
print("Results saved to benchmark_results.csv")
