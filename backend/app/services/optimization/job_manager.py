from app.core.exceptions import ServiceError
from app.models.problem import OptimizationProblem
from app.services.optimization.job import Job
from app.services.optimization.bindings import _optimize
from app.services.geocoding import GeocodingService
from app.services.routing import RoutingService

import asyncio
import httpx2
import uuid


# Responsible for creating Jobs, running Jobs, returning Jobs
class JobManager:
    def __init__(self) -> None:
        self._jobs:  dict[str, Job]    = {}
        self._tasks: set[asyncio.Task] = set()
        

    # Create a Job
    def create(self) -> Job:
        # Init Job with uuid job_id
        job = Job(str(uuid.uuid4()))
        self._jobs[job.id] = job

        return job


    # Get a stored Job
    def get(
        self,
        job_id: str
    ) -> Job | None:
        return self._jobs.get(job_id)


    def queue(
        self,
        job: Job,
        problem: OptimizationProblem
    ):
        # Create a task for Job's execution; Ensure task is removed from set after finishing
        task = asyncio.create_task(self._run(job, problem))
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)


    # 2-Fold: Perform any Service calls (geocoding, routing), then create an asyncio task for ga_cpp execution
    async def _run(
        self,
        job:     Job,
        problem: OptimizationProblem
    ):
        job.publish(
            event_type="status",
            data={"status": "preparing"}
        )

        # Add cost matrix from Routing Service if no matrix provided
        if not problem.cost_matrix:
            try:
                async with httpx2.AsyncClient(timeout=15.0) as client:
                    router = RoutingService(client)

                    problem.cost_matrix = await router.get_cost_matrix(
                        coordinates=[loc.coordinates for loc in problem.locations], # type: ignore
                        cost_metric=problem.cost_metric
                    )
            except Exception as exc:
                job.publish(
                    event_type="error",
                    data={"message": str(exc)}
                )
                return
        
            
        # Signal running state
        job.publish(
            event_type="status",
            data={"status": "running"}
        )

        # Run optimize in thread, given callback uses job's publish_from_worker to post snapshots to event queueopt
        try:
            result = await asyncio.to_thread(
                _optimize,
                problem,
                lambda route, cost, generation: 
                    job.publish_from_worker(
                        event_type="progress",
                        data={
                            "route": route + [route[0]],
                            "cost": cost,
                            "generation": generation
                        } 
                    )
            )
        except Exception as exc:
            job.publish(
                event_type="error",
                data={"message": str(exc)}
            )
            return

        # Get round-trip route of locations
        ordered_route = [problem.locations[i] for i in result.route] + [problem.locations[result.route[0]]]

        # Signal getting waypoint status
        job.publish(
            event_type="status",
            data={"status": "routing"}
        )

        try:
            async with httpx2.AsyncClient(timeout=15.0) as client:
                router = RoutingService(client)

                route_geo = await router.route(
                    [loc.coordinates for loc in ordered_route] # type: ignore
                )
        except Exception as exc:
            job.publish(
                event_type="error",
                data={"message": str(exc)}
            )
            return

        # Publish completed event with result data and waypoints
        job.publish(
            event_type="completed",
            data={
                "route": ordered_route,
                "cost": result.cost,
                "cost_metric": problem.cost_metric,
                "generation": result.generation,
                "route_geometry": route_geo
            }
        )
        


    