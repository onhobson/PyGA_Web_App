from typing import Any

from collections import deque
from datetime import datetime, timezone
from typing import AsyncGenerator
import asyncio


EVENT_HISTORY_LIMIT = 1000

# Encapsulates a single GA Job instance. Contains associated info and methods
class Job:
    def __init__(self, job_id: str) -> None:
        self.id            = job_id
        self.status        = "queued"
        self.last_event_id = 0

        self.created_at = datetime.now(timezone.utc)
        
        self.events: deque[dict[str, Any]] = deque(maxlen=EVENT_HISTORY_LIMIT)

        self.loop    = asyncio.get_running_loop()
        self.changed = asyncio.Event()


    # Publish an event to event queue
    def publish(
        self,
        event_type: str,
        data:       dict[str, Any]
    ) -> None:
        self.last_event_id += 1

        self.events.append({
            "id": self.last_event_id,
            "event": event_type,
            "data": data
        })

        # Update Job status
        if event_type == "status":
            self.status = data["status"]

        elif event_type == "completed":
            self.status = "completed"

        elif event_type == "error":
            self.status = "failed"

        # Signal consumers
        self.changed.set()


    # Schedule an event for publishing using Job's loop
    def publish_from_worker(
        self,
        event_type: str,
        data:       dict[str, Any]
    ) -> None:
        self.loop.call_soon_threadsafe(self.publish, event_type, data)


    # Returns events after given event id
    def events_after(
        self,
        event_id: int
    ) -> list[dict[str, Any]]:
        return [event for event in self.events if event["id"] > event_id]


    # Returns async gen for streaming job updates.
    async def stream(
        self,
        last_event_id: int = 0
    ) -> AsyncGenerator[dict[str, Any], None]:
        cursor = last_event_id

        while True:
            # Yield any existing events after last event id
            for event in self.events_after(cursor):
                cursor = event["id"]
                yield event

            # If Job done, return
            if cursor >= self.last_event_id and self.status in ("completed", "failed"):
                return
            
            # Clear publish's signal and wait for new event
            self.changed.clear()
            await self.changed.wait()

