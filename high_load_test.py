
import requests
import time
import statistics
import csv
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

API_URL = "http://127.0.0.1:8000/hung-process-prediction/5408"

TOTAL_REQUESTS = 500
CONCURRENT_USERS = 50

results = []


def send_request(request_number):
    start_time = time.perf_counter()

    try:
        response = requests.get(API_URL, timeout=20)
        elapsed = time.perf_counter() - start_time

        response.raise_for_status()

        data = response.json()

        if data.get("pid") != 5408:
            raise ValueError("Unexpected PID")

        return {
            "request": request_number,
            "status": "Success",
            "response_time_ms": round(elapsed * 1000, 2),
            "error": ""
        }

    except (requests.RequestException, ValueError) as error:
        elapsed = time.perf_counter() - start_time

        return {
            "request": request_number,
            "status": "Failed",
            "response_time_ms": round(elapsed * 1000, 2),
            "error": str(error)
        }


print("TACHYONPULSE HIGH-LOAD TEST")
print("=" * 45)
print("Total Requests:", TOTAL_REQUESTS)
print("Concurrent Workers:", CONCURRENT_USERS)

start_test = time.perf_counter()

with ThreadPoolExecutor(max_workers=CONCURRENT_USERS) as executor:

    futures = [
        executor.submit(send_request, i + 1)
        for i in range(TOTAL_REQUESTS)
    ]

    for future in as_completed(futures):
        result = future.result()
        results.append(result)

        if len(results) % 50 == 0:
            print(f"Completed: {len(results)}/{TOTAL_REQUESTS}")

total_duration = time.perf_counter() - start_test

successes = [
    item for item in results
    if item["status"] == "Success"
]

failures = [
    item for item in results
    if item["status"] == "Failed"
]

response_times = [
    item["response_time_ms"]
    for item in results
]

success_rate = len(successes) / TOTAL_REQUESTS * 100

# Save detailed results
with open("high_load_results.csv", "w", newline="") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=[
            "request",
            "status",
            "response_time_ms",
            "error"
        ]
    )
    writer.writeheader()
    writer.writerows(results)

# Display summary
print("\nHIGH-LOAD TEST RESULTS")
print("=" * 45)

print("Total Requests:", TOTAL_REQUESTS)
print("Successful Requests:", len(successes))
print("Failed Requests:", len(failures))
print("Success Rate:", round(success_rate, 2), "%")

if response_times:
    print(
        "Average Response Time:",
        round(statistics.mean(response_times), 2),
        "ms"
    )
    print("Maximum Response Time:", max(response_times), "ms")
    print("Minimum Response Time:", min(response_times), "ms")

print("Total Duration:", round(total_duration, 2), "seconds")

print(
    "Throughput:",
    round(len(successes) / total_duration, 2),
    "successful requests/second"
)

print("\nResults saved to high_load_results.csv")
print("High-load test completed!")
