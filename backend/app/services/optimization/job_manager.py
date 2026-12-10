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
        

    def create(self) -> Job:
        '''Creates a Job with a unique job_id. Returns the Job instance.'''
        # Init Job with uuid job_id
        job = Job(str(uuid.uuid4()))
        self._jobs[job.id] = job

        return job


    def get(
        self,
        job_id: str
    ) -> Job | None:
        '''Returns a Job instance for given job_id, or None if not found.'''
        return self._jobs.get(job_id)


    def queue(
        self,
        job: Job,
        problem: OptimizationProblem
    ):
        '''
        Schedules a Job for execution. Creates an asyncio task for the Job's execution.
        
        Args:
            job (Job): Job instance to be executed
            problem (OptimizationProblem): Optimization problem data for the Job to solve
        '''
        task = asyncio.create_task(self._run(job, problem))
        self._tasks.add(task)

        # Remove task from set when done
        task.add_done_callback(self._tasks.discard)


    async def _run(
        self,
        job:     Job,
        problem: OptimizationProblem
    ):
        '''
        Executes a Job. Performs any necessary Service calls before running the optimization algorithm in a separate thread.
        Publishes events to the Job's event queue for status updates, progress, and completion.

        Args:
            job (Job): Job instance to be executed
            problem (OptimizationProblem): Optimization problem data for the Job to solve
        Note:
            If any exception occurs, publishes an error event to the Job's event queue and returns.
        '''
        job.publish(
            event_type="status",
            data={"status": "preparing"}
        )

        # TODO: Remove this check once addresses use external IDs
        for i, loc in enumerate(problem.locations):
            assert loc.id == i
            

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

        # Get route geometry from Routing Service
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
                "route": result.route,
                "route_detailed": ordered_route,
                "cost": result.cost,
                "cost_metric": problem.cost_metric,
                "generation": result.generation,
                "route_geometry": route_geo
            }
        )
        


    