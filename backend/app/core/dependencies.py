from app.services.optimization import JobManager as _JobManager
from app.services.optimization import Job as _Job

from typing import Annotated
from fastapi import Request, Depends, HTTPException


def _get_job_manager(request: Request) -> _JobManager:
    return request.app.state.job_manager

JobManagerDep = Annotated[_JobManager, Depends(_get_job_manager)]


def _validate_job_id(request: Request) -> _Job | None:
    if (job_id := request.query_params.get("job_id")) is None:
        raise HTTPException(
            status_code=404, 
            detail="'job_id' query parameter not supplied"
        )
    if (job := request.app.state.job_manager.get(job_id)) is None:
        raise HTTPException(
            status_code=404,
            detail=f"Job was not found with job_id: '{job_id}'"
        )
    return job

JobDep = Annotated[_Job, Depends(_validate_job_id)]

