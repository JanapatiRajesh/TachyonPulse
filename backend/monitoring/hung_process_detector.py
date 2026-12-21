
import time
import sqlite3
import psutil
import statistics

from pathlib import Path
from datetime import datetime, timedelta


class HungProcessDetector:

    def __init__(self, timeout_seconds=5, db_path=None):

        if timeout_seconds <= 0:
            raise ValueError("Timeout must be positive")

        self.timeout_seconds = timeout_seconds

        self.last_heartbeat = {}
        self.process_states = {}
        self.incident_started = {}

        if db_path is None:
            db_path = (
                Path(__file__).resolve().parents[1]
                / "hung_process_history.db"
            )

        self.db_path = str(db_path)

        self._initialize_database()

    def _get_connection(self):
        return sqlite3.connect(self.db_path, timeout=10)

    def _initialize_database(self):

        with self._get_connection() as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS hung_process_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pid INTEGER NOT NULL,
                    event TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    duration_seconds REAL
                )
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_hung_process_pid
                ON hung_process_events(pid)
            """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS heartbeat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pid INTEGER NOT NULL,
                    timestamp TEXT NOT NULL,
                    interval_seconds REAL
                )
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_heartbeat_pid
                ON heartbeat_history(pid)
            """)

    def _record_event(
        self, pid, event_type, timestamp, duration=None
    ):

        with self._get_connection() as connection:

            connection.execute("""
                INSERT INTO hung_process_events (
                    pid, event, timestamp, duration_seconds
                )
                VALUES (?, ?, ?, ?)
            """, (
                pid,
                event_type,
                timestamp.isoformat(),
                duration
            ))

    # Save heartbeat samples
    def _record_heartbeat(self, pid, timestamp, interval):

        with self._get_connection() as connection:

            connection.execute("""
                INSERT INTO heartbeat_history (
                    pid, timestamp, interval_seconds
                )
                VALUES (?, ?, ?)
            """, (
                pid,
                timestamp.isoformat(),
                interval
            ))

    # Receive heartbeat
    def heartbeat(self, pid):

        if pid <= 0:
            raise ValueError("PID must be positive")

        current_time = time.monotonic()

        previous_heartbeat = self.last_heartbeat.get(pid)

        interval = None

        if previous_heartbeat is not None:
            interval = round(
                current_time - previous_heartbeat, 4
            )

        self.last_heartbeat[pid] = current_time

        self._record_heartbeat(
            pid,
            datetime.now(),
            interval
        )

        previous_status = self.process_states.get(pid)

        self.process_states[pid] = "responsive"

        if previous_status == "unresponsive":

            started = self.incident_started.pop(pid, None)

            recovered_at = datetime.now()

            duration = (
                time.monotonic() - started
                if started is not None else 0
            )

            self._record_event(
                pid,
                "recovered",
                recovered_at,
                round(duration, 2)
            )

        return {
            "pid": pid,
            "status": "responsive",
            "timestamp": datetime.now().isoformat()
        }

    # Check process health
    def check_process(self, pid):

        if pid <= 0:
            raise ValueError("PID must be positive")

        try:

            process = psutil.Process(pid)

            if not process.is_running():
                return {
                    "pid": pid,
                    "status": "not_running"
                }

            if pid not in self.last_heartbeat:
                return {
                    "pid": pid,
                    "status": "unknown",
                    "message": "No heartbeat received yet"
                }

            elapsed = (
                time.monotonic() - self.last_heartbeat[pid]
            )

            status = (
                "unresponsive"
                if elapsed > self.timeout_seconds
                else "responsive"
            )

            previous_status = self.process_states.get(pid)

            if (
                status == "unresponsive"
                and previous_status != "unresponsive"
            ):

                self.incident_started[pid] = time.monotonic()

                self._record_event(
                    pid,
                    "unresponsive",
                    datetime.now()
                )

            self.process_states[pid] = status

            return {
                "pid": pid,
                "process_name": process.name(),
                "status": status,
                "seconds_since_heartbeat": round(elapsed, 2),
                "timeout_seconds": self.timeout_seconds,
                "checked_at": datetime.now().isoformat()
            }

        except psutil.NoSuchProcess:
            return {"pid": pid, "status": "not_found"}

        except psutil.AccessDenied:
            return {"pid": pid, "status": "access_denied"}

    # Predictive Hung Process Detection
    def get_predictive_status(self, pid):

        if pid <= 0:
            raise ValueError("PID must be positive")

        with self._get_connection() as connection:

            connection.row_factory = sqlite3.Row

            rows = connection.execute("""
                SELECT timestamp, interval_seconds
                FROM heartbeat_history
                WHERE pid = ?
                  AND interval_seconds IS NOT NULL
                ORDER BY id DESC
                LIMIT 10
            """, (pid,)).fetchall()

            latest_row = connection.execute("""
                SELECT timestamp
                FROM heartbeat_history
                WHERE pid = ?
                ORDER BY id DESC
                LIMIT 1
            """, (pid,)).fetchone()

        intervals = [
            float(row["interval_seconds"])
            for row in reversed(rows)
        ]

        if latest_row is None:

            return {
                "pid": pid,
                "risk_score": 0,
                "risk_level": "Unknown",
                "prediction": "Insufficient heartbeat history",
                "heartbeat_samples": 0,
                "average_interval_seconds": 0,
                "heartbeat_delay_seconds": 0,
                "timeout_seconds": self.timeout_seconds
            }

        # Calculate heartbeat delay
        if pid in self.last_heartbeat:

            elapsed = (
                time.monotonic() - self.last_heartbeat[pid]
            )

        else:

            latest_timestamp = datetime.fromisoformat(
                latest_row["timestamp"]
            )

            elapsed = max(
                0,
                (datetime.now() - latest_timestamp).total_seconds()
            )

        average_interval = (
            statistics.mean(intervals)
            if intervals else 0
        )

        heartbeat_variability = (
            statistics.pstdev(intervals)
            if len(intervals) > 1 else 0
        )

        # Current heartbeat delay score
        delay_score = min(
            elapsed / self.timeout_seconds, 1.5
        ) * 30

        # Average heartbeat interval score
        average_score = min(
            average_interval / self.timeout_seconds, 1
        ) * 25

        # Heartbeat variability score
        variability_score = min(
            heartbeat_variability / self.timeout_seconds, 1
        ) * 15

        # Detect increasing heartbeat intervals
        trend_score = 0

        if len(intervals) >= 6:

            previous_intervals = intervals[-6:-3]
            recent_intervals = intervals[-3:]

            previous_average = statistics.mean(
                previous_intervals
            )

            recent_average = statistics.mean(
                recent_intervals
            )

            if (
                recent_average > previous_average * 1.25
                and recent_average - previous_average > 0.1
            ):
                trend_score = 15

        risk_score = round(
            min(
                100,
                delay_score
                + average_score
                + variability_score
                + trend_score
            )
        )

        # Corrected risk classification
        if elapsed >= self.timeout_seconds:

            risk_level = "High"
            risk_score = 100

            prediction = (
                "Process has exceeded heartbeat timeout "
                "and is unresponsive"
            )

        elif risk_score >= 40:

            risk_level = "Medium"

            prediction = (
                "Heartbeat delays increasing; monitor closely"
            )

        else:

            risk_level = "Low"

            prediction = (
                "Process heartbeat appears stable"
            )

        return {
            "pid": pid,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "prediction": prediction,
            "heartbeat_samples": len(intervals),
            "average_interval_seconds": round(
                average_interval, 3
            ),
            "heartbeat_variability_seconds": round(
                heartbeat_variability, 3
            ),
            "heartbeat_delay_seconds": round(elapsed, 2),
            "timeout_seconds": self.timeout_seconds,
            "trend_detected": trend_score > 0,
            "checked_at": datetime.now().isoformat()
        }

    # Get persistent event history
    def get_events(self, pid):

        if pid <= 0:
            raise ValueError("PID must be positive")

        with self._get_connection() as connection:

            connection.row_factory = sqlite3.Row

            rows = connection.execute("""
                SELECT
                    pid,
                    event,
                    timestamp,
                    duration_seconds
                FROM hung_process_events
                WHERE pid = ?
                ORDER BY id ASC
            """, (pid,)).fetchall()

        events = [dict(row) for row in rows]

        return {
            "pid": pid,
            "total_events": len(events),
            "events": events
        }

    # Incident analytics
    def get_analytics(self, pid):

        if pid <= 0:
            raise ValueError("PID must be positive")

        history = self.get_events(pid)
        events = history["events"]

        total_incidents = sum(
            1 for event in events
            if event["event"] == "unresponsive"
        )

        recovered_incidents = sum(
            1 for event in events
            if event["event"] == "recovered"
        )

        durations = [
            float(event["duration_seconds"])
            for event in events
            if (
                event["event"] == "recovered"
                and event["duration_seconds"] is not None
            )
        ]

        average_recovery_time = (
            sum(durations) / len(durations)
            if durations else 0
        )

        unresolved_incidents = max(
            0,
            total_incidents - recovered_incidents
        )

        current_duration = 0

        if unresolved_incidents > 0:

            latest_unresponsive = next(
                (
                    event for event in reversed(events)
                    if event["event"] == "unresponsive"
                ),
                None
            )

            if latest_unresponsive:

                started_at = datetime.fromisoformat(
                    latest_unresponsive["timestamp"]
                )

                current_duration = max(
                    0,
                    (datetime.now() - started_at).total_seconds()
                )

        longest_duration = max(
            durations + (
                [current_duration]
                if unresolved_incidents > 0 else []
            ),
            default=0
        )

        return {
            "pid": pid,
            "total_incidents": total_incidents,
            "recovered_incidents": recovered_incidents,
            "unresolved_incidents": unresolved_incidents,
            "average_recovery_time_seconds": round(
                average_recovery_time, 2
            ),
            "longest_unresponsive_duration_seconds": round(
                longest_duration, 2
            ),
            "current_unresolved_duration_seconds": round(
                current_duration, 2
            )
        }

    # Recovery trend analysis
    def get_recovery_trends(self, pid, days=7):

        if pid <= 0:
            raise ValueError("PID must be positive")

        if days < 1 or days > 90:
            raise ValueError("Days must be between 1 and 90")

        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=days - 1)

        with self._get_connection() as connection:

            connection.row_factory = sqlite3.Row

            rows = connection.execute("""
                SELECT
                    date(timestamp) AS event_date,

                    SUM(
                        CASE
                            WHEN event = 'unresponsive' THEN 1
                            ELSE 0
                        END
                    ) AS total_incidents,

                    SUM(
                        CASE
                            WHEN event = 'recovered' THEN 1
                            ELSE 0
                        END
                    ) AS recovered_incidents,

                    AVG(
                        CASE
                            WHEN event = 'recovered'
                            THEN duration_seconds
                            ELSE NULL
                        END
                    ) AS average_recovery_time_seconds

                FROM hung_process_events

                WHERE pid = ?
                  AND date(timestamp) >= ?

                GROUP BY date(timestamp)
                ORDER BY date(timestamp) ASC

            """, (pid, start_date.isoformat())).fetchall()

        daily_data = {
            row["event_date"]: row
            for row in rows
        }

        trends = []

        for index in range(days):

            current_date = (
                start_date + timedelta(days=index)
            ).isoformat()

            row = daily_data.get(current_date)

            trends.append({
                "date": current_date,
                "total_incidents": (
                    row["total_incidents"] if row else 0
                ),
                "recovered_incidents": (
                    row["recovered_incidents"] if row else 0
                ),
                "average_recovery_time_seconds": round(
                    row["average_recovery_time_seconds"] or 0,
                    2
                ) if row else 0
            })

        return {
            "pid": pid,
            "days": days,
            "trends": trends
        }
