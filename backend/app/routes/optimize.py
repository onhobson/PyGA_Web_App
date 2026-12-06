from app.core.dependencies import JobManagerDep, JobDep
from app.models.problem import OptimizationProblem
from app.services.optimization import Job, parse_addresses

from fastapi import APIRouter, Body, Header
from fastapi.sse import ServerSentEvent, EventSourceResponse
from typing import Annotated, AsyncIterable


router = APIRouter(prefix="/api/optimize", tags=["optimization"])


# POST problem info in JSON body. Creates a Job instance and schedules for execution. Returns Job id and stream url
@router.post("/")
async def create_job(
    job_manager: JobManagerDep,
    problem:     OptimizationProblem = Body(embed=True),
):
    await parse_addresses(problem)
    job = job_manager.create()
    job_manager.queue(job, problem)

    return {
        "job": {
            "job_id": job.id,
            "locations": [
                {"id": i, "location": loc} for i, loc in enumerate(problem.locations)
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
    

# Subscribes to SSE streaming. SSE sends Job data snapshots at regular intervals. Uses Last-Event-Id header for reconnecting
@router.get("/stream", response_class=EventSourceResponse)
async def stream_job(
    job_id: str,
    job: JobDep,
    last_event_id: Annotated[int, Header(alias="Last-Event-Id", ge=0)] = 0
) -> AsyncIterable[ServerSentEvent]:
    async for event in job.stream(last_event_id):
        yield ServerSentEvent(
            id=str(event["id"]),
            event=event["event"],
            data=event["data"]
        )

