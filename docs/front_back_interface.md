
# Overview

### Behavior

The frontend must allow the user to input TSP data. This includes:
 - Addresses (for each stop on the TSP route)
 - Cost metric (distance vs duration)
As well as input relevant for the underlying Genetic Algorithm heuristic:
 - Operators (crossover/mutate)
 - Config options (such as elite count and tournament size)
 - Termination behavior (max generations and stopping generation early)

Address information is required to be supplied. All other input data has default values if the user does not supply explicit selections.

After inputting data, one of two things may happen:
 - The user receives a validation error
 - The TSP data is stored in a Job instance and queued for execution

If a validation error occurs, the error is relayed to the user. This may involve improperly formatted data or missing data.
Ideally, the only error a typical user would likely see is one relating to an invalid address. 
The user should be notified of the bad address(es) and prompted to correct it/them for resubmission.

If the data is accepted, the associated Job is created and queued. The Job id is returned to the frontend, which automatically begins streaming Job updates.
Job updates are displayed on a map. The map shows each stop given in the TSP data, and the current best route given by the streamed updates. 
During streaming, the route line is simply a straight line between each stop on the map.

If an error occurs while the Job is executing, the user should be notified.   
Otherwise, once the job completes, the backend routes the best found TSP solution. The route is converted to GeoJSON and placed in the last stream update, which also includes metric and stop data, before closing the stream.

The frontend uses this GeoJSON route to display the final TSP solution with detailed road routing, rather than simply a straight line.
The frontend also displays relevant metrics returned by the final stream update.


## Dataflow

Frontend initiates process. Sends POST request with JSON body to backend. Request includes TSP information.

```JSON
{
    "problem": {
        "config": {...},

        "locations": [
            {...},
            {...},
            ...
        ],

        "operators": {
            "crossover": [...],
            "mutate": [...]
        },

        "termination_policy": {...},

        "cost_metric": ...
    }
}
```

Backend receives request data. If a validation error occurs, 422 is returned. Pydantic validation errors and address errors return using the same format:

```JSON
{
  "detail": [
    {
      "type": "invalid_address_error",
      "msg": "The given address could not be parsed correctly",
      "input": {
        "address": "bad address"
      }
    },
    {
      "type": "invalid_address_error",
      "msg": "The given address could not be parsed correctly",
      "input": {
        "address": "bad address2"
      }
    }
  ]
}
```

If no error occurs, Job is created with TSP data and queued. Job ID is returned in response:

```JSON
{
  "job": {
    "id": "2f74bb49-a1d5-4610-935b-5fd6c65e133b",
    "locations": [
        {"id": 0, "location": Location},
        {"id": 1, "location": Location}, ...
    ]
  },
  "status": "queued",
  "events_url": "/api/optimize/stream?job_id=2f74bb49-a1d5-4610-935b-5fd6c65e133b"
}
```

Frontend uses response to establish to event stream using GET request to `/stream` endpoint with `job_id` query parameter.

Backend publishes updates to event stream using SSE:

```py
yield ServerSentEvent(
    id=1,
    event="preparing",
    data={
        "status": "preparing"
    }
)
```
Or

```py
yield ServerSentEvent(
    id=5,
    event="progress",
    data={
        "route": [...],
        "cost": 12345,
        "generation": 200
    }
)
```

Data field contents depend on event type.

Frontend consumes these events until either the job execution completes or an error occurs. Both events are published into the event stream for consumption.
