

# Responsible for creating Jobs, running Jobs, returning Jobs
class JobManager:
    def __init__(self) -> None:
        # _jobs = dict of job_id: Job
        # _tasks = set of all active tasks (asyncio task holding an GA thread)
        ...

    # Create a Job, create a task for job
    def create(
        self,
        # Problem
    ):
        ...
        # Init Job with uuid Id

        # Create task
            # Coroutine = _run
            # Params = Job, Problem

        # Return Job


    # Get a stored Job
    def get(
        self,
        job_id: str
    ):
        ...


    # 2-Fold: Perform any Service calls (geocoding, routing), then create an asyncio task for ga_cpp execution
    async def _run(
        self,
        # Job
        # Problem
    ):
        ...

        # Geocode:
            # Send Locations
            # Get Coordinates (embedded in each Location)

        # Cost matrix:
            # Send Coordinates
            # Get float matrix (costs)

        # Run optimize in thread, given callback calls job's publish_from_worker
            # Send Problem, Matrix, Callback
            # Publish events to Job
            # Return RoutingResult

        # Get route waypoints (GeoJSON)
            # Send coordinate list constructed from RoutingResult route
            # Get GeoJSON data

        # Publish completed event with result data and waypoints
        


    