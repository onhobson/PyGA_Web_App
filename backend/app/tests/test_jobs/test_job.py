import asyncio
import pytest

from app.services.optimization.job import Job


# region publish

@pytest.mark.asyncio
async def test_publish_appends_events_to_event_queue():
    job = Job("1")

    job.publish("progress", {"generation": 1})
    job.publish("progress", {"generation": 2})

    assert job.events[0] == {
        "id": 1,
        "event": "progress",
        "data": {"generation": 1}
    }
    assert job.events[1] == {
        "id": 2,
        "event": "progress",
        "data": {"generation": 2}
    }

@pytest.mark.asyncio
async def test_publish_updates_job_status():
    job = Job("1")

    job.publish("status", {"status": "running"})
    assert job.status == "running"

    job.publish("completed", {"generation": 10})
    assert job.status == "completed"

    job.publish("error", {"message": "something went wrong"})
    assert job.status == "failed"

@pytest.mark.asyncio
async def test_publish_sets_changed_event():
    job = Job("1")

    assert not job.changed.is_set()

    job.publish("progress", {"generation": 1})
    assert job.changed.is_set()

@pytest.mark.asyncio
async def test_publish_events_have_incrementing_ids():
    job = Job("1")

    job.publish("progress", {"generation": 1})
    job.publish("progress", {"generation": 2})
    job.publish("progress", {"generation": 3})

    assert job.events[0]["id"] == 1
    assert job.events[1]["id"] == 2
    assert job.events[2]["id"] == 3

# region publish_from_worker

@pytest.mark.asyncio
async def test_publish_from_worker_publishes_in_job_loop():
    job = Job("1")

    await asyncio.to_thread(
        job.publish_from_worker, "progress", {"generation": 5}
    )
    await asyncio.wait_for(job.changed.wait(), timeout=1)

    assert job.events[0] == {
        "id": 1,
        "event": "progress",
        "data": {"generation": 5}
    }

# region stream

@pytest.mark.asyncio
async def test_stream_waits_for_events_and_finishes_on_completion():
    job = Job("1")

    # Collects events in list until stream is closed, then returns
    async def collect():
        return [event async for event in job.stream()]

    consumer = asyncio.create_task(collect())
    assert not consumer.done()

    job.publish("progress", {"generation": 2})
    job.publish("completed", {"generation": 10})

    # wait_for ensures that a hanging stream fails timely
    events = await asyncio.wait_for(consumer, timeout=1)

    assert events[0]["event"] == "progress"
    assert events[0]["data"] == {"generation": 2}
    assert events[1]["event"] == "completed"
    assert events[1]["data"] == {"generation": 10}

@pytest.mark.asyncio
@pytest.mark.parametrize(
    "last_event_id", (0, 1, 3)
)
async def test_stream_reconnects_at_given_id(last_event_id):
    job = Job("1")

    job_data = [
        ("progress", {"generation": 2}),
        ("progress", {"generation": 3}),
        ("progress", {"generation": 4}),
        ("completed", {"generation": 10}),
    ]

    for event, data in job_data[:2]:
        job.publish(event, data)

    # Collects events in list until stream is closed, then returns
    async def collect(id):
        return [event async for event in job.stream(id)]

    consumer = asyncio.create_task(collect(last_event_id))
    assert not consumer.done()

    for event, data in job_data[2:]:
        job.publish(event, data)

    # wait_for ensures that a hanging stream fails timely
    events = await asyncio.wait_for(consumer, timeout=1)

    for i, (event, data) in enumerate(job_data[last_event_id:]):
        assert events[i]["id"] == last_event_id + i + 1
        assert events[i]["event"] == event
        assert events[i]["data"] == data

@pytest.mark.asyncio
async def test_stream_waits_for_changed_event():
    job = Job("1")

    # Collects events in list until stream is closed, then returns
    async def collect():
        return [event async for event in job.stream()]

    consumer = asyncio.create_task(collect())
    assert not consumer.done()

    # Wait for a moment to ensure stream is waiting for changed event
    await asyncio.sleep(0.1)
    assert not consumer.done()

    # Setting status and signal should trigger stream to end
    job.status = "completed"
    job.changed.set()

    # wait_for ensures that a hanging stream fails timely
    await asyncio.wait_for(consumer, timeout=1)
    assert consumer.exception() is None

# region events_after

@pytest.mark.asyncio
async def test_events_after_gives_events_after_id():
    job = Job("1")

    job_data = [
        ("progress", {"generation": 2}),
        ("progress", {"generation": 3}),
        ("progress", {"generation": 4}),
        ("completed", {"generation": 10}),
    ]

    for event, data in job_data:
        job.publish(event, data)

    job_events = [event for event in job.events]

    assert job.events_after(0) == job_events
    assert job.events_after(1) == job_events[1:]
    assert job.events_after(3) == job_events[3:]
    assert job.events_after(4) == []


