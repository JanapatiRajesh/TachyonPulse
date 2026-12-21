
import requests
import time
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed

API_URL = "http://127.0.0.1:8000/hung-process-prediction/5408"

TOTAL_REQUESTS = 100
CONCURRENT_USERS = 10

response_times = []
success_count = 0
failure_count = 0


def send_request(request_number):
    start_time = time.perf_counter()

    try:
        response = requests.get(API_URL, timeout=15)
        elapsed = time.perf_counter() - start_time

        response.raise_for_status()

        data = response.json()

        if data.get("pid") != 5408:
            raise ValueError("Unexpected PID in response")

        return {
            "success": True,
            "time": elapsed
        }

    except (requests.RequestException, ValueError) as error:
        print(f"Request {request_number} failed: {error}")

        return {
            "success": False,
            "time": None
        }


print("TACHYONPULSE API STRESS TEST")
print("=" * 45)
print("Total Requests:", TOTAL_REQUESTS)
print("Concurrent Users:", CONCURRENT_USERS)

start_test = time.perf_counter()

with ThreadPoolExecutor(max_workers=CONCURRENT_USERS) as executor:

    futures = [
        executor.submit(send_request, i + 1)
        for i in range(TOTAL_REQUESTS)
    ]

    for future in as_completed(futures):
        result = future.result()

        if result["success"]:
            success_count += 1
            response_times.append(result["time"])
        else:
            failure_count += 1

total_duration = time.perf_counter() - start_test

print("\nSTRESS TEST RESULTS")
print("=" * 45)

print("Total Requests:", TOTAL_REQUESTS)
print("Successful Requests:", success_count)
print("Failed Requests:", failure_count)

if response_times:
    print(
        "Average Response Time:",
        round(statistics.mean(response_times) * 1000, 2),
        "ms"
    )

    print(
        "Maximum Response Time:",
        round(max(response_times) * 1000, 2),
        "ms"
    )

    print(
        "Minimum Response Time:",
        round(min(response_times) * 1000, 2),
        "ms"
    )

print("Total Duration:", round(total_duration, 2), "seconds")
print(
    "Throughput:",
    round(success_count / total_duration, 2),
    "successful requests/second"
)

print("\nStress test completed!")
