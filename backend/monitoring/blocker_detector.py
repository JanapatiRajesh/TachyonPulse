
import asyncio
from collections import deque
from datetime import datetime


class EventLoopBlockerDetector:

    def __init__(
        self,
        threshold_ms=20,
        interval_ms=10,
        max_events=100
    ):
        if threshold_ms <= 0 or interval_ms <= 0:
            raise ValueError("Threshold and interval must be positive")

        self.threshold_ms = threshold_ms
        self.interval_ms = interval_ms
        self.events = deque(maxlen=max_events)

        self._task = None
        self._running = False

    async def start(self):
        if self._running:
            return

        self._running = True
        self._task = asyncio.create_task(self._monitor())

    async def stop(self):
        self._running = False

        if self._task is not None:
            self._task.cancel()

            try:
                await self._task
            except asyncio.CancelledError:
                pass

            self._task = None

    def _get_severity(self, delay_ms):
        if delay_ms >= 500:
            return "critical"
        elif delay_ms >= 50:
            return "high"
        return "warning"

    async def _monitor(self):
        loop = asyncio.get_running_loop()
        interval = self.interval_ms / 1000

        while self._running:
            expected_time = loop.time() + interval
            await asyncio.sleep(interval)
            actual_time = loop.time()

            delay_ms = max(
                0,
                (actual_time - expected_time) * 1000
            )

            if delay_ms >= self.threshold_ms:
                self.events.append({
                    "timestamp": datetime.now().isoformat(),
                    "delay_ms": round(delay_ms, 2),
                    "threshold_ms": self.threshold_ms,
                    "severity": self._get_severity(delay_ms),
                    "message": "Event loop delay detected"
                })

    def get_events(self):
        return list(self.events)
