from app.core.dependencies import JobManagerDep, JobDep
from app.models.problem import OptimizationProblemDraft
from app.services.optimization import Job, parse_addresses

from fastapi import APIRouter, Body, Header
from fastapi.sse import ServerSentEvent, EventSourceResponse
from typing import Annotated, Any, AsyncIterable


router = APIRouter(prefix="/api/optimize", tags=["optimization"])


@router.post("/", status_code=201)
async def create_job(
    job_manager:   JobManagerDep,
    problem_draft: OptimizationProblemDraft = Body(embed=True, alias="problem"),
) -> dict[str, Any]:
    '''
    Creates a Job from given problem
    Creates task for job and schedules for execution.

    Args:
        job_manager (JobManagerDep): Dependency injection for JobManager
        problem (OptimizationProblem): Body data; Optimization problem data
    Returns:
        dict: Job info including job_id, locations, status, and events_url for streaming
    '''
    problem = await parse_addresses(problem_draft)
    job = job_manager.create()
    job_manager.queue(job, problem)

    return {
        "job": {
            "job_id": job.id,
            "locations": [
                {**loc.model_dump()} for i, loc in enumerate(problem.locations)
            ]
        },
        "status": job.status,
        "events_url": f"/api/optimize/stream?job_id={job.id}"
    }




# Returns Job info. Includes route if Job is completed
# @router.get("/{job_id}")
# async def get_job(
#     job: Job
# ):
    

@router.get("/stream", response_class=EventSourceResponse)
async def stream_job(
    job_id: str,
    job: JobDep,
    last_event_id: Annotated[int, Header(alias="Last-Event-Id", ge=0)] = 0
) -> AsyncIterable[ServerSentEvent]:
    '''
    Subscribes to SSE streaming. SSE sends Job data snapshots at regular intervals. Uses Last-Event-Id header for reconnecting.

    Args:
        job_id (str): Query param; Job ID to stream
        job (JobDep): Dependency injection for Job
        last_event_id (int): Header param; Last Event ID received by the client
    Returns:
        AsyncIterable[ServerSentEvent]: Async generator yielding ServerSentEvent objects for streaming
    '''
    async for event in job.stream(last_event_id):
        yield ServerSentEvent(
            id=str(event["id"]),
            event=event["event"],
            data=event["data"]
        )


@router.put("/cancel")
async def cancel_job(
    job_id: str,
    job: JobDep
):
    # TODO
    ...
