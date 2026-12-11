# PyGA Web Application

PyGA is a full-stack traveling-salesman-style route optimizer. Users enter
named locations and genetic-algorithm settings, then submit a problem to the
backend. The backend geocodes the locations, builds a cost matrix,
runs the C++ optimization library through nanobind, and sends live results back
to the frontend as Server-Sent Events (SSE). The frontend displays the evolving
route and, when optimization finishes, renders the detailed road route on an
interactive MapLibre map.

### Frontend - React

The frontend is a responsive React 19 and TypeScript application built with
Vite. It provides:

- Location entry and a built-in set of sample locations
- Genetic-algorithm population, crossover, mutation, and termination controls
- Distance or duration as the routing cost metric
- Live optimization status, cost, generation, route, and event data
- MapLibre markers for resolved locations
- Provisional route lines during optimization and detailed GeoJSON road routes
  after completion

Custom hooks manage the problem draft, SSE lifecycle, optimization state, and
event delivery. A Tailwind CSS layout organizes the interface into problem,
results, and map panels.

### Backend - FastAPI

The backend is a FastAPI application that exposes the optimization API. Pydantic
models validate incoming problems and configuration. FastAPI dependencies
provide in-memory job access, and a job manager queues work as asynchronous
tasks.

The genetic algortihm library used can be found at: [ga_cpp](https://github.com/onhobson/ga_cpp)

The backend:

1. Geocodes locations with Nominatim when coordinates are not supplied.
2. Requests a distance or duration cost matrix from OSRM when needed.
3. Runs the C++ `ga_cpp` implementation through Python nanobind bindings.
4. Executes the native optimization in a worker thread to avoid blocking the
   asynchronous event loop.
5. Publishes status, progress, completion, and failure events to an SSE stream.
6. Requests the final detailed route geometry from OSRM.

The native implementation is packaged into the `py_ga` Python module. 

## More Information

- [Frontend README](frontend/README.md) - React interface, hooks, components,
  types, map rendering, and frontend development
- [Backend README](backend/README.md) - FastAPI application, services, jobs,
  SSE behavior, configuration, and backend development
- [Frontend-backend interface](docs/front_back_interface.md) - Request, event,
  and response flow

## Basic Usage

### Enter locations and configure the optimization

Add named stops manually or load the built-in sample locations. Configure
crossover and mutation operators, GA population settings, the termination
policy, and whether route cost should use distance or duration.

<div align="center">
  <img
    src="./docs/assets/PyGA_config.gif"
    alt="Entering locations and configuring optimization"
    width="800"
  />
</div>

### Monitor optimization progress

Submit the problem to create a job. The status panel updates with the current
generation, best cost, route order, and recent SSE events.

<div align="center">
  <img
    src="./docs/assets/PyGA_status.gif"
    alt="Optimization status and event updates"
    width="800"
  />
</div>

### View the live and final routes

While the genetic algorithm runs, the map shows the best route found so far as
straight-line segments. When the job completes, it displays the detailed OSRM
road geometry and the final route metrics.

<div align="center">
  <img
    src="./docs/assets/PyGA_map.gif"
    alt="Live route updates and detailed final route"
    width="800"
  />
</div>

## Installation

### Requirements

#### Backend

- Python 3.10+
- CMake 3.28+
- A C++20-compatible compiler

#### External APIs

- Nominatim for address geocoding
- OSRM for cost matrices and route geometry

Both services must have usable OSM data for the locations submitted by users.

#### Frontend

- Node.js
- npm

### Cloning

```powershell
git clone "https://github.com/onhobson/PyGA_Web_App"
cd PyGA_Web_App
```

### Installing the Backend

From the project root:

```powershell
cd backend
```

Create and activate a virtual environment:

For Windows:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

For Linux or macOS:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install the package and native bindings:

```bash
pip install -e .
```

Create `backend/.env` and configure the external service URLs:

```dotenv
NOMINATIM_BASE_URL=https://<nominatim-host>
OSRM_BASE_URL=https://<osrm-host>
```

### Installing the Frontend

From the project root:

```powershell
cd frontend
npm install
```

Create `frontend/.env` and point it to the running FastAPI origin:

```dotenv
VITE_API_URL=http://localhost:8000
```

## Running

### Start the Backend

From the project root, with the virtual environment active:

```powershell
cd backend
uvicorn app.main:app --reload
```

The API listens on `http://localhost:8000` by default.

### Start the Frontend

In a separate terminal, from the project root:

```powershell
cd frontend
npm run dev
```

Open the URL printed by Vite, normally `http://localhost:5173`. The backend CORS
configuration allows this development origin.
