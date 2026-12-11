# PyGA Web Application Backend

The backend is a FastAPI application that turns routing requests into
genetic-algorithm optimization jobs. It validates and geocodes locations,
obtains routing data, runs the C++ GA implementation through Python bindings,
and streams job progress to clients with Server-Sent Events (SSE).

The implementation under `app/` is organized around Pydantic request models,
FastAPI routes and dependencies, external-service adapters, and job management.

The content under `cpp/` contains CMake configuration and library fetching files,
nanobind bindings, and C++ code linking the bindings to the [ga_cpp](https://github.com/onhobson/ga_cpp) library.

`python/py_ga` is the Python module wrapper for the bindings.

## Technology

### Python
- **FastAPI**: HTTP API, dependency injection, CORS, and SSE responses
- **Pydantic**: Request, result, and configuration models and validation
- **httpx2**: Asynchronous calls to Nominatim and OSRM
- **asyncio**: Concurrent geocoding, job scheduling, event streams, and threaded GA execution
- **pytest**: Unit tests for models, services, jobs, and the job manager

### C++
- **nanobind**: Python bindings for the C++ [ga_cpp](https://github.com/onhobson/ga_cpp) routing library
- **CMake**: Fetching external C++ libraries and building the C++ binding code
- **GTest**: Unit testing for C++ functions

## Application Structure

```text
app/
  main.py                  FastAPI app initialization and set up
  routes/                  HTTP endpoints
  models/                  Pydantic models for locations, problems, GA configuration, and GeoJSON
  services/
    geocoding/             Nominatim address geocoding
    routing/               OSRM cost matrices and route geometry
    optimization/          Jobs, job scheduling, and nanobind integration
  core/
    dependencies.py        FastAPI dependencies for the job manager and jobs
    exceptions.py          Backend and external-service exceptions
    exception_handlers.py  JSON error responses
  tests/                   pytest test suite
```

The C++ implementation and build configuration live outside `app/` in
`backend/cpp/`. The installed Python package exposed by nanobind is
`py_ga`.

## Request Flow

1. `POST /api/optimize/` receives an `OptimizationProblemDraft`.
2. Pydantic validates the locations and optional cost matrix.
3. Addresses without coordinates are geocoded concurrently with Nominatim.
4. The job manager creates a job and schedules its work as an `asyncio` task.
5. If no cost matrix was supplied, OSRM calculates a distance or duration matrix.
6. The GA runs in a worker thread through `py_ga.RoutingOptimizer` and
   `py_ga.optimize`, keeping the FastAPI event loop responsive.
7. Progress callbacks publish route snapshots to the job's event history.
8. OSRM provides detailed GeoJSON route geometry for the final ordered route.
9. Clients receive status, progress, completion, or failure events from
   `GET /api/optimize/stream?job_id=<id>`.

The SSE stream supports the `Last-Event-Id` header. Jobs retain a bounded event
history and replay events newer than the supplied ID, allowing clients to
reconnect without discarding already-received events.

## API

- `POST /api/optimize/` - creates and queues an optimization job
- `GET /api/optimize/stream` - streams job events over SSE

The optimization POST response includes the generated job ID, resolved
locations, initial status, and the SSE URL. Invalid addresses and external
service failures are translated into structured JSON error responses.

## Configuration

Create `backend/.env` with the external service URLs:

```dotenv
NOMINATIM_BASE_URL=https://<nominatim-host>
OSRM_BASE_URL=https://<osrm-host>
```

The Nominatim URL is used for geocoding (converting an address into coordinates), and the OSRM URL is used for
cost-matrix and route-geometry requests.

## Development

Install the backend from the `backend/` directory:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[test]"
```

Run the API:

```powershell
python -m app.main
```

Run the backend tests:

```powershell
pytest
```
