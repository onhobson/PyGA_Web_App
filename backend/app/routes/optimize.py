from fastapi import APIRouter



router = APIRouter(prefix="/api/optimize", tags=["optimization"])


# POST problem info in JSON body. Creates a Job instance and schedules for execution. Returns Job id and stream url
@router.post("/")
async def create_job(
    # Problem
):
    ...

# Returns Job info. Includes route if Job is completed
@router.get("/{job_id}")
async def get_job(
    job_id: str
):
    ...

# Subscribes to SSE streaming. SSE sends Job data snapshots at regular intervals. Uses Last-Event-Id header for reconnecting
@router.get("/{job_id}/stream")
async def stream_job():
    ...
