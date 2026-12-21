
import asyncio
import sqlite3

from pathlib import Path
from datetime import datetime
from typing import Dict, Set

from fastapi import (
    FastAPI,
    HTTPException,
    WebSocket,
    WebSocketDisconnect
)

from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from backend.monitoring.process_monitor import get_process_snapshot
from backend.monitoring.thread_dump import capture_thread_dump
from backend.monitoring.async_task_analyzer import capture_async_tasks
from backend.monitoring.hung_process_detector import HungProcessDetector

from backend.profiler.differential_profiler import (
    generate_differential_flamegraph
)


app = FastAPI(
    title="TachyonPulse",
    description="Workload Monitoring and Performance Analysis Platform",
    version="1.0.0"
)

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


# Hung process detector
hung_detector = HungProcessDetector(timeout_seconds=5)


# --------------------------------------------------
# REAL-TIME RISK NOTIFICATION MANAGER
# --------------------------------------------------

class RiskNotificationManager:

    def __init__(self):
        self.connections: Dict[int, Set[WebSocket]] = {}

    async def connect(self, pid: int, websocket: WebSocket):

        await websocket.accept()

        if pid not in self.connections:
            self.connections[pid] = set()

        self.connections[pid].add(websocket)

    def disconnect(self, pid: int, websocket: WebSocket):

        if pid in self.connections:

            self.connections[pid].discard(websocket)

            if not self.connections[pid]:
                del self.connections[pid]

    async def broadcast(self, pid: int, alert: dict):

        clients = list(self.connections.get(pid, set()))

        message = {
            "event": "risk_alert",
            "id": alert["id"],
            "pid": pid,
            "risk_level": alert["risk_level"],
            "risk_score": alert["risk_score"],
            "prediction": alert["prediction"],
            "timestamp": alert["timestamp"]
        }

        for websocket in clients:

            try:
                await websocket.send_json(message)

            except Exception:
                self.disconnect(pid, websocket)


risk_notification_manager = RiskNotificationManager()


# --------------------------------------------------
# PERSISTENT RISK ALERT DATABASE
# --------------------------------------------------

DB_PATH = (
    Path(__file__).resolve().parent
    / "hung_process_history.db"
)


def initialize_alert_database():

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS predictive_risk_alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pid INTEGER NOT NULL,
                risk_level TEXT NOT NULL,
                risk_score INTEGER NOT NULL,
                prediction TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_predictive_alerts_pid
            ON predictive_risk_alerts(pid)
        """)


initialize_alert_database()


# --------------------------------------------------
# RECORD RISK ALERT WHEN LEVEL CHANGES
# --------------------------------------------------

def record_risk_alert(prediction_data):

    pid = prediction_data["pid"]
    risk_level = prediction_data["risk_level"]
    risk_score = prediction_data["risk_score"]

    if risk_level not in ("Low", "Medium", "High"):
        return None

    with sqlite3.connect(DB_PATH) as connection:

        cursor = connection.execute("""
            SELECT risk_level
            FROM predictive_risk_alerts
            WHERE pid = ?
            ORDER BY id DESC
            LIMIT 1
        """, (pid,))

        previous = cursor.fetchone()

        previous_level = previous[0] if previous else None

        if previous_level == risk_level:
            return None

        timestamp = datetime.now().astimezone().isoformat()

        cursor = connection.execute("""
            INSERT INTO predictive_risk_alerts (
                pid,
                risk_level,
                risk_score,
                prediction,
                timestamp
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            pid,
            risk_level,
            risk_score,
            prediction_data["prediction"],
            timestamp
        ))

        return {
            "id": cursor.lastrowid,
            "pid": pid,
            "risk_level": risk_level,
            "risk_score": risk_score,
            "prediction": prediction_data["prediction"],
            "timestamp": timestamp
        }


# --------------------------------------------------
# HOME AND HEALTH
# --------------------------------------------------

@app.get("/")
def home():

    return {
        "project": "TachyonPulse",
        "status": "running",
        "message": "Welcome to TachyonPulse"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy",
        "backend": "operational"
    }


# --------------------------------------------------
# PROCESS MONITORING
# --------------------------------------------------

@app.get("/process/{pid}")
def monitor_process(pid: int):

    if pid <= 0:
        raise HTTPException(
            status_code=400,
            detail="PID must be positive"
        )

    try:
        return get_process_snapshot(pid)

    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))

    except PermissionError as error:
        raise HTTPException(status_code=403, detail=str(error))


# --------------------------------------------------
# THREAD DUMP ANALYZER
# --------------------------------------------------

@app.get("/threads/{pid}")
def get_thread_dump(pid: int):

    if pid <= 0:
        raise HTTPException(
            status_code=400,
            detail="PID must be positive"
        )

    try:
        return capture_thread_dump(pid)

    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))

    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))

    except PermissionError as error:
        raise HTTPException(status_code=403, detail=str(error))

    except RuntimeError as error:
        raise HTTPException(status_code=500, detail=str(error))


# --------------------------------------------------
# ASYNCIO TASK ANALYZER
# --------------------------------------------------

@app.get("/async-tasks/{pid}")
def get_async_tasks(pid: int):

    if pid <= 0:
        raise HTTPException(
            status_code=400,
            detail="PID must be positive"
        )

    try:
        return capture_async_tasks(pid)

    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))

    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))

    except PermissionError as error:
        raise HTTPException(status_code=403, detail=str(error))

    except RuntimeError as error:
        raise HTTPException(status_code=500, detail=str(error))


# --------------------------------------------------
# HUNG PROCESS HEARTBEAT
# --------------------------------------------------

@app.post("/heartbeat/{pid}")
def register_heartbeat(pid: int):

    if pid <= 0:
        raise HTTPException(
            status_code=400,
            detail="PID must be positive"
        )

    try:
        return hung_detector.heartbeat(pid)

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


# --------------------------------------------------
# LIGHTWEIGHT HUNG PROCESS STATUS
# --------------------------------------------------

@app.get("/hung-process-status/{pid}")
def check_hung_process_status(pid: int):

    if pid <= 0:
        raise HTTPException(
            status_code=400,
            detail="PID must be positive"
        )

    result = hung_detector.check_process(pid)

    if result["status"] == "not_found":
        raise HTTPException(status_code=404, detail="Process not found")

    if result["status"] == "access_denied":
        raise HTTPException(status_code=403, detail="Access denied")

    return result


# --------------------------------------------------
# HUNG PROCESS EVENT HISTORY
# --------------------------------------------------

@app.get("/hung-process-history/{pid}")
def get_hung_process_history(pid: int):

    if pid <= 0:
        raise HTTPException(
            status_code=400,
            detail="PID must be positive"
        )

    try:
        return hung_detector.get_events(pid)

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


# --------------------------------------------------
# HUNG PROCESS INCIDENT ANALYTICS
# --------------------------------------------------

@app.get("/hung-process-analytics/{pid}")
def hung_process_analytics(pid: int):

    if pid <= 0:
        raise HTTPException(
            status_code=400,
            detail="PID must be positive"
        )

    return hung_detector.get_analytics(pid)


# --------------------------------------------------
# HUNG PROCESS RECOVERY TRENDS
# --------------------------------------------------

@app.get("/hung-process-recovery-trends/{pid}")
def hung_process_recovery_trends(pid: int, days: int = 7):

    if pid <= 0:
        raise HTTPException(
            status_code=400,
            detail="PID must be positive"
        )

    if days < 1 or days > 90:
        raise HTTPException(
            status_code=400,
            detail="Days must be between 1 and 90"
        )

    return hung_detector.get_recovery_trends(pid, days)


# --------------------------------------------------
# PREDICTIVE HUNG PROCESS DETECTION
# --------------------------------------------------

@app.get("/hung-process-prediction/{pid}")
async def hung_process_prediction(pid: int):

    if pid <= 0:
        raise HTTPException(
            status_code=400,
            detail="PID must be positive"
        )

    try:

        result = hung_detector.get_predictive_status(pid)

        new_alert = record_risk_alert(result)

        # Send real-time notification only on risk transition
        if new_alert:

            await risk_notification_manager.broadcast(
                pid,
                new_alert
            )

        return result

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


# --------------------------------------------------
# PERSISTENT PREDICTIVE RISK ALERT HISTORY
# --------------------------------------------------

@app.get("/risk-alerts/{pid}")
def get_risk_alerts(pid: int):

    if pid <= 0:
        raise HTTPException(
            status_code=400,
            detail="PID must be positive"
        )

    with sqlite3.connect(DB_PATH) as connection:

        connection.row_factory = sqlite3.Row

        cursor = connection.execute("""
            SELECT
                id,
                pid,
                risk_level,
                risk_score,
                prediction,
                timestamp
            FROM predictive_risk_alerts
            WHERE pid = ?
            ORDER BY id DESC
            LIMIT 100
        """, (pid,))

        alerts = [
            dict(row)
            for row in cursor.fetchall()
        ]

    return {
        "pid": pid,
        "total_alerts": len(alerts),
        "alerts": alerts
    }


# --------------------------------------------------
# REAL-TIME PREDICTIVE RISK NOTIFICATION WEBSOCKET
# --------------------------------------------------

@app.websocket("/ws/risk-alerts/{pid}")
async def risk_alert_websocket(websocket: WebSocket, pid: int):

    if pid <= 0:

        await websocket.accept()

        await websocket.send_json({
            "error": "PID must be a positive integer"
        })

        await websocket.close()
        return

    await risk_notification_manager.connect(pid, websocket)

    try:

        await websocket.send_json({
            "event": "connected",
            "pid": pid,
            "message": "Risk notification connection established"
        })

        # Keep connection alive until client disconnects
        while True:
            await websocket.receive_text()

    except WebSocketDisconnect:

        risk_notification_manager.disconnect(pid, websocket)

    except Exception:

        risk_notification_manager.disconnect(pid, websocket)


# --------------------------------------------------
# FULL HUNG PROCESS DETECTION WITH THREAD DUMP
# --------------------------------------------------

@app.get("/hung-process/{pid}")
def check_hung_process(pid: int):

    if pid <= 0:
        raise HTTPException(
            status_code=400,
            detail="PID must be positive"
        )

    result = hung_detector.check_process(pid)

    if result["status"] == "not_found":
        raise HTTPException(status_code=404, detail="Process not found")

    if result["status"] == "access_denied":
        raise HTTPException(status_code=403, detail="Access denied")

    if result["status"] == "unresponsive":

        try:
            result["thread_dump"] = capture_thread_dump(pid)

        except Exception as error:
            result["thread_dump_error"] = str(error)

    return result


# --------------------------------------------------
# DIFFERENTIAL FLAMEGRAPH GENERATION
# --------------------------------------------------

@app.post("/profiles/differential/{pid}")
def create_differential_profile(pid: int):

    if pid <= 0:
        raise HTTPException(
            status_code=400,
            detail="PID must be positive"
        )

    try:
        return generate_differential_flamegraph(pid)

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))

    except RuntimeError as error:
        raise HTTPException(status_code=500, detail=str(error))


# --------------------------------------------------
# DIFFERENTIAL FLAMEGRAPH REPORT
# --------------------------------------------------

@app.get("/profiles/report")
def get_differential_report():

    report_path = (
        Path(__file__).resolve().parents[1]
        / "profiles"
        / "differential.html"
    )

    if not report_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Differential report not found"
        )

    return FileResponse(
        path=report_path,
        media_type="text/html",
        headers={
            "Content-Disposition": "inline; filename=differential.html"
        }
    )


# --------------------------------------------------
# REAL-TIME PROCESS MONITORING WEBSOCKET
# --------------------------------------------------

@app.websocket("/ws/process/{pid}")
async def process_websocket(websocket: WebSocket, pid: int):

    await websocket.accept()

    if pid <= 0:

        await websocket.send_json({
            "error": "PID must be a positive integer"
        })

        await websocket.close()
        return

    try:

        while True:

            try:

                snapshot = get_process_snapshot(pid)

                await websocket.send_json(snapshot)

            except (ValueError, PermissionError) as error:

                await websocket.send_json({
                    "error": str(error)
                })

                await websocket.close()
                break

            await asyncio.sleep(2)

    except WebSocketDisconnect:

        print(f"WebSocket disconnected for PID {pid}")
