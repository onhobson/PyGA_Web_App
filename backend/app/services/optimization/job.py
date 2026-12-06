from typing import Any

from collections import deque
from datetime import datetime, timezone
from typing import AsyncGenerator
import asyncio


EVENT_HISTORY_LIMIT = 1000


class Job:
    '''Represents a single optimization Job. Contains job_id, status, event queue, and methods for publishing events and streaming events via SSE.'''
    def __init__(self, job_id: str) -> None:
        self.id            = job_id
        self.status        = "queued"
        self.last_event_id = 0

        self.created_at = datetime.now(timezone.utc)
        
        self.events: deque[dict[str, Any]] = deque(maxlen=EVENT_HISTORY_LIMIT)

        self.loop    = asyncio.get_running_loop()
        self.changed = asyncio.Event()


    def publish(
        self,
        event_type: str,
        data:       dict[str, Any]
    ) -> None:
        '''
        Publishes an event to the Job's event queue. Updates Job status if `event_type` is "status", "completed", or "error".   
        Signals any consumers waiting for new events.

        Args:
            event_type (str): Type of event being published.
            data (dict): Event data, which must include a "status" key if `event_type` is "status".
        '''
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


    def publish_from_worker(
        self,
        event_type: str,
        data:       dict[str, Any]
    ) -> None:
        '''Schedules an event for publishing using the Job's event loop. Used for publishing events from background threads.'''
        self.loop.call_soon_threadsafe(self.publish, event_type, data)


    def events_after(
        self,
        event_id: int
    ) -> list[dict[str, Any]]:
        '''Returns a list of events with id greater than the given event_id.'''
        return [event for event in self.events if event["id"] > event_id]


    async def stream(
        self,
        last_event_id: int = 0
    ) -> AsyncGenerator[dict[str, Any], None]:
        '''
        Subscribes to SSE streaming. SSE sends Job data snapshots at regular intervals.

        Args:
            last_event_id (int): Last event id received by the client. Used for reconnecting mid-stream. Defaults to 0.
        Yields:
            dict: Event data for streaming, including event id, type, and data.
        '''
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

