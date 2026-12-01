

# Encapsulates a single GA Job instance. Contains associated info and methods
class Job:
    def __init__(self) -> None:
        # event queue
        # asyncio loop reference
        # asyncio.Event for signaling updates
        ...

    # Publish an event to event queue
    def publish(self):
        ...


    # Schedule an event for publishing using Job's loop
    def publish_from_worker(self):
        # loop.call_soon_threadsafe
        ...


    # Returns events after given event id
    def events_after(self):
        ...


    # Returns async gen for streaming job updates.
    async def stream(self):
        ...
