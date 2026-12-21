
import asyncio
import time
from concurrent.futures import ThreadPoolExecutor

from fastapi import FastAPI, Query

app = FastAPI(
    title="TachyonPulse Workload Simulator",
    description="Simulates CPU, async and thread workloads",
    version="1.0.0"
)

executor = ThreadPoolExecutor(max_workers=4)


@app.get("/")
def home():
    return {
        "project": "TachyonPulse",
        "status": "running",
        "message": "Workload simulator is ready"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


def cpu_task(seconds: float):
    start = time.perf_counter()
    count = 0

    while time.perf_counter() - start < seconds:
        count += 1

    return {
        "workload": "CPU",
        "iterations": count
    }


@app.get("/workload/cpu")
async def cpu_workload(
    seconds: float = Query(default=2, ge=0.1, le=10)
):
    loop = asyncio.get_running_loop()

    result = await loop.run_in_executor(
        executor,
        cpu_task,
        seconds
    )

    return result


async def async_task(task_id: int):
    await asyncio.sleep(2)

    return {
        "task_id": task_id,
        "status": "completed"
    }


@app.get("/workload/async")
async def async_workload(
    tasks: int = Query(default=5, ge=1, le=100)
):
    start = time.perf_counter()

    results = await asyncio.gather(
        *(async_task(i) for i in range(tasks))
    )

    return {
        "workload": "async",
        "total_tasks": tasks,
        "execution_time": round(
            time.perf_counter() - start, 3
        ),
        "results": results
    }


def thread_task(task_id: int):
    time.sleep(2)

    return {
        "thread_task": task_id,
        "status": "completed"
    }


@app.get("/workload/thread")
async def thread_workload(
    tasks: int = Query(default=4, ge=1, le=20)
):
    loop = asyncio.get_running_loop()
    start = time.perf_counter()

    results = await asyncio.gather(
        *(
            loop.run_in_executor(
                executor,
                thread_task,
                i
            )
            for i in range(tasks)
        )
    )

    return {
        "workload": "thread",
        "total_tasks": tasks,
        "execution_time": round(
            time.perf_counter() - start, 3
        ),
        "results": results
    }


@app.get("/workload/block")
async def blocking_workload(
    seconds: float = Query(default=2, ge=0.1, le=5)
):
    start = time.perf_counter()

    # Intentionally blocks the event loop.
    time.sleep(seconds)

    return {
        "workload": "event_loop_blocking",
        "blocked_seconds": round(
            time.perf_counter() - start, 3
        )
    }
