from typing import Any


# Encapsulates a single GA Job instance. Contains associated info and methods
class Job:
    def __init__(self) -> None:
        # event queue
        # asyncio loop reference
        # asyncio.Event for signaling updates
        # status
        ...

    # Publish an event to event queue
    def publish(
        self,
        event_type: str,
        data: dict[str, Any]
    ):
        ...
        # Append event
            # Event ID
            # Event type
            # Event data

        # Update Job status

        # Signal consumers


    # Schedule an event for publishing using Job's loop
    def publish_from_worker(
        self,
        event_type: str,
        data: dict[str, Any]
    ):
        # loop.call_soon_threadsafe
        ...


    # Returns events after given event id
    def events_after(
        self,
        event_id: int
    ):
        ...


    # Returns async gen for streaming job updates.
    async def stream(
        self,
        last_event_id: int = 0
    ):
        ...
        # Yield any existing events after last event id

        # If Job done, return
        
        # Clear publish's signal

        # Await for new signal
