
'''
State consists of jobs and tasks. 
Current Jobs dict will be changed in near future for multiple worker capabilities and persistent storage.
Tasks will likely undergo similar change, without storage feature


Functions:
    create(problem)
        Creates a Job from problem
        Creates task for job

    get(job id)
        Returns Job with job id, or None if no Job with job id

    _run(Job, problem)
        Calls Job.publish:
            status: preparing
            status: running
            progress data
            status: routing
            completed data

            And error messages at:
                router.get_cost_matrix
                _optimize
                router.route

        External services:
            RoutingService:
                .get_cost_matrix(coord list)
                .route(coord list)

        _optimize in worker thread


'''
import asyncio
from types import SimpleNamespace

import pytest

from app.models.problem import OptimizationProblem
from app.models.location import Location, Coordinates
from app.services.optimization import job_manager, Job


# region fixtures

@pytest.fixture
def locations():
    return [
        Location(id=0, name="A", address="123 Main Street", coordinates=Coordinates(lng=0, lat=0)),
        Location(id=1, name="B", address="456 Other Street", coordinates=Coordinates(lng=1, lat=1)),
    ]

@pytest.fixture
def problem(locations):
    return OptimizationProblem(
        locations=locations
    )

# Dummy AsyncClient so tests dont create real connections
class FakeClient:
    def __init__(self, timeout = None) -> None:
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc_info):
        pass
    

# Dummy RoutingService to return fixed responses
class FakeRouter:
    def __init__(self, geometry) -> None:
        self.geometry = geometry

    async def route(self, coordinates = None):
        return self.geometry

    async def get_cost_matrix(self, coordinates, cost_metric = None):
        return [[0, 1], [1, 0]]

# region create

@pytest.mark.asyncio
async def test_create_creates_jobs_with_unique_ids():
    ITERATIONS = 100

    manager = job_manager.JobManager()
    job_ids = set()

    for _ in range(ITERATIONS):
        job = manager.create()

        assert isinstance(job, Job)
        assert job.id not in job_ids

        job_ids.add(job.id)

# region get

@pytest.mark.asyncio
async def test_get_returns_job_if_exists():
    manager = job_manager.JobManager()
    job = manager.create()

    assert isinstance(manager.get(job.id), Job)

@pytest.mark.asyncio
async def test_get_returns_none_if_job_does_not_exist():
    manager = job_manager.JobManager()

    assert manager.get("bad id") is None

# region queue

@pytest.mark.asyncio
async def test_queue_runs_job_and_publishes_result(monkeypatch, problem):
    geometry = {"type": "test-geometry"}
    
    monkeypatch.setattr(job_manager.httpx2, "AsyncClient", FakeClient)
    monkeypatch.setattr(job_manager, "RoutingService", lambda client: FakeRouter(geometry))

    def fake_optimize(problem, callback):
        callback([1, 0], 12.3, 4)
        return SimpleNamespace(route=[1, 0], cost=12.3, generation=4) # Mimics dot notation access of RoutingResult

    monkeypatch.setattr(job_manager, "_optimize", fake_optimize)
    
    manager = job_manager.JobManager()
    job = manager.create()
    manager.queue(job, problem)

    async def collect_events():
        return [event async for event in job.stream()]

    events = await asyncio.wait_for(collect_events(), timeout=1)
    event_types = [event["event"] for event in events]

    assert [event["data"]["status"] for event in events if event["event"] == "status"] == ["preparing", "running", "routing"]
    assert event_types.count("progress") == 1
    assert event_types[-1] == "completed"

    assert events[-1]["data"]["cost"] == 12.3
    assert events[-1]["data"]["generation"] == 4
    assert events[-1]["data"]["route_geometry"] == geometry

@pytest.mark.asyncio
async def test_queued_run_reports_error_in_matrix_retrieval(monkeypatch, problem):
    monkeypatch.setattr(job_manager.httpx2, "AsyncClient", FakeClient)
    monkeypatch.setattr(job_manager, "RoutingService", lambda client: FakeRouter(geometry=None))

    def fake_get_cost_matrix(self, coordinates, cost_metric = None):
        raise Exception("Matrix retrieval failed")

    monkeypatch.setattr(FakeRouter, "get_cost_matrix", fake_get_cost_matrix)

    manager = job_manager.JobManager()
    job = manager.create()
    manager.queue(job, problem)

    async def collect_events():
        return [event async for event in job.stream()]

    events = await asyncio.wait_for(collect_events(), timeout=1)

    assert events[-1]["event"] == "error"
    assert events[-1]["data"]["message"] == "Matrix retrieval failed"
    assert job.status == "failed"
    
@pytest.mark.asyncio
async def test_queued_run_reports_error_in_optimize(monkeypatch, problem):
    monkeypatch.setattr(job_manager.httpx2, "AsyncClient", FakeClient)
    monkeypatch.setattr(job_manager, "RoutingService", lambda client: FakeRouter(geometry=None))

    def fake_optimize(problem, callback):
        raise Exception("Optimization failed")
    
    monkeypatch.setattr(job_manager, "_optimize", fake_optimize)
    
    manager = job_manager.JobManager()
    job = manager.create()
    manager.queue(job, problem)

    async def collect_events():
        return [event async for event in job.stream()]

    events = await asyncio.wait_for(collect_events(), timeout=1)
    
    assert events[-1]["event"] == "error"
    assert events[-1]["data"]["message"] == "Optimization failed"
    assert job.status == "failed"

@pytest.mark.asyncio
async def test_queued_run_reports_error_in_routing(monkeypatch, problem):
    monkeypatch.setattr(job_manager.httpx2, "AsyncClient", FakeClient)
    monkeypatch.setattr(job_manager, "RoutingService", lambda client: FakeRouter(None))

    def fake_optimize(problem, callback):
        callback([1, 0], 12.3, 4)
        return SimpleNamespace(route=[1, 0], cost=12.3, generation=4) # Mimics dot notation access of RoutingResult

    monkeypatch.setattr(job_manager, "_optimize", fake_optimize)

    def fake_route(self, coordinates):
        raise Exception("Routing failed")

    monkeypatch.setattr(FakeRouter, "route", fake_route)

    manager = job_manager.JobManager()
    job = manager.create()
    manager.queue(job, problem)

    async def collect_events():
        return [event async for event in job.stream()]

    events = await asyncio.wait_for(collect_events(), timeout=1)

    assert events[-1]["event"] == "error"
    assert events[-1]["data"]["message"] == "Routing failed"
    assert job.status == "failed"

    