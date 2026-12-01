

# Responsible for creating Jobs, running Jobs, returning Jobs
class JobManager:
    def __init__(self) -> None:
        # _jobs = dict of job_id: Job
        # _tasks = set of all active tasks (asyncio task holding an GA thread)
        ...

    # Create a Job, create a task for job
    def create(self):
        ...


    # Get a stored Job
    def get(self):
        ...


    # 2-Fold: Perform any Service calls (geocoding, routing), then create an asyncio task for ga_cpp execution
    async def _run(self):
        ...


    