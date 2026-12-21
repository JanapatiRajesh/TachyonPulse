
import asyncio
import time
import os
import urllib.request
import urllib.error

from concurrent.futures import ThreadPoolExecutor
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.monitoring.blocker_detector import EventLoopBlockerDetector


app = FastAPI(title="TachyonPulse Test Workload")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

executor = ThreadPoolExecutor(max_workers=4)

detector = EventLoopBlockerDetector(
    threshold_ms=20,
    interval_ms=10
)

# Heartbeat configuration
BACKEND_URL = "http://127.0.0.1:8000"
PROCESS_PID = os.getpid()
HEARTBEAT_INTERVAL = 2

heartbeat_enabled = True
heartbeat_task = None


def send_heartbeat():
    """Send heartbeat to backend."""

    url = f"{BACKEND_URL}/heartbeat/{PROCESS_PID}"

    request = urllib.request.Request(
        url,
        data=b"",
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=3) as response:
            return response.status == 200

    except (urllib.error.URLError, TimeoutError, OSError):
        return False


async def automatic_heartbeat():
    """Send heartbeat automatically when enabled."""

    while True:
        try:
            if heartbeat_enabled:
                success = await asyncio.to_thread(send_heartbeat)

                if not success:
                    print("Heartbeat delivery failed")
            else:
                print("Heartbeat paused for testing")

        except Exception as error:
            print(f"Heartbeat error: {error}")

        await asyncio.sleep(HEARTBEAT_INTERVAL)


@app.on_event("startup")
async def startup():
    global heartbeat_task

    await detector.start()

    heartbeat_task = asyncio.create_task(
        automatic_heartbeat()
    )

    print(f"TachyonPulse workload PID: {PROCESS_PID}")
    print("Automatic heartbeat monitoring started")


@app.on_event("shutdown")
async def shutdown():
    global heartbeat_task

    if heartbeat_task is not None:
        heartbeat_task.cancel()

        try:
            await heartbeat_task
        except asyncio.CancelledError:
            pass

        heartbeat_task = None

    await detector.stop()


@app.get("/")
async def home():
    return {
        "status": "running",
        "pid": PROCESS_PID
    }


@app.get("/heartbeat-status")
async def heartbeat_status():
    return {
        "pid": PROCESS_PID,
        "automatic_heartbeat": (
            heartbeat_task is not None
            and not heartbeat_task.done()
        ),
        "heartbeat_enabled": heartbeat_enabled,
        "interval_seconds": HEARTBEAT_INTERVAL
    }


@app.post("/heartbeat-pause")
async def pause_heartbeat():
    global heartbeat_enabled

    heartbeat_enabled = False

    return {
        "pid": PROCESS_PID,
        "heartbeat_enabled": False,
        "message": "Heartbeat paused"
    }


@app.post("/heartbeat-resume")
async def resume_heartbeat():
    global heartbeat_enabled

    heartbeat_enabled = True

    return {
        "pid": PROCESS_PID,
        "heartbeat_enabled": True,
        "message": "Heartbeat resumed"
    }


@app.get("/cpu")
async def cpu_work():
    end = time.perf_counter() + 60
    count = 0

    while time.perf_counter() < end:
        count += 1

    return {"iterations": count}


@app.get("/cpu-heavy")
async def cpu_heavy_work():
    end = time.perf_counter() + 60
    count = 0

    while time.perf_counter() < end:
        count += 1
        count *= 2
        count //= 2

    return {"iterations": count}


@app.get("/async")
async def async_work():
    await asyncio.sleep(10)
    return {"status": "async completed"}


def thread_work():
    time.sleep(10)
    return {"status": "thread completed"}


@app.get("/thread")
async def thread_route():
    loop = asyncio.get_running_loop()

    return await loop.run_in_executor(
        executor,
        thread_work
    )


@app.get("/block")
async def blocking_work():
    time.sleep(3)
    return {"status": "blocking completed"}


@app.get("/blockers")
async def get_blockers():
    events = detector.get_events()

    return {
        "count": len(events),
        "events": events
    }
