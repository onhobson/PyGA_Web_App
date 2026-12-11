# PyGA Web Application Frontend

The frontend is a React and TypeScript single-page application for creating
routing optimization problems, submitting them to the FastAPI backend, and
displaying the result. It provides location and GA configuration controls,
live optimization status and event updates, and a route map.

The implementation uses Vite for development and builds, Tailwind CSS for
styling, and MapLibre GL JS for interactive route visualization.

## Technology

- **React 19**: Component UI and application state
- **TypeScript**: Typed API payloads, problem drafts, and component props
- **Vite**: Development server and production bundling
- **Tailwind CSS 4**: Responsive utility-based layout and styling
- **MapLibre GL JS**: Base map, location markers, navigation controls, and route layers
- **Server-Sent Events**: Live progress and completion updates from the backend

## Application Structure

<pre><code>
src/
  main.tsx                 React entry point
  App.tsx                  Three-panel application layout
  api.ts                   Backend HTTP client
  index.css                Tailwind styles import
  components/
    problem/               Location and GA configuration inputs
    optimization/          Status, address list, and event log
    map/                   MapLibre map and route rendering
  hooks/
    useDraftState.tsx      Problem draft and sample locations
    useOptimization.tsx    Job lifecycle and SSE state
    useEventDripFeed.tsx   Throttled delivery of incoming events <a href="#event-drip-feed-note" style="font-style: italic">See Note</a>
  types/
    drafts.ts              Frontend optimization request types
    payloads.ts            Backend SSE event types
    optimization.ts        Backend job and response types
</code></pre>

## Interface

The application has three main areas:

- **Optimization Problem**: Add or remove named locations, load the built-in
  Detroit-area sample locations, enable crossover and mutation operators,
  set the maximum generation count, and choose distance or duration as the cost
  metric.
- **Optimization Panel**: Show the current status, route, cost, generation,
  resolved locations, and a scrollable event log. The address and event sections
  can be resized vertically.
- **Map**: Display backend-resolved location markers and fit the map bounds
  around them. Progress routes are drawn as provisional straight-line segments;
  the completed job replaces them with detailed GeoJSON geometry from OSRM.

After a job starts, the problem configuration collapses and can be reopened
while the other two panels expand. The layout uses a responsive column grid,
with single-column behavior on small screens and a three-column desktop layout.

## Request and Event Flow

1. `useDraftState` maintains the optimization problem draft.
2. `ProblemPanel` submits the draft to `POST /api/optimize`.
3. `api.ts` sends the draft in the backend's `{ "problem": ... }` body shape.
4. `useOptimization` stores the returned job ID, resolved locations, and SSE URL.
5. `EventSource` opens the SSE stream and handles `status`, `progress`,
   `completed`, and `error` events.
6. Incoming events update the route, cost, generation, status, location data,
   and event log. `useEventDripFeed` slows high-frequency updates so route
   progress remains perceptible.
7. A completion event adds the detailed route geometry and closes the active
   EventSource connection.

The frontend is typed independently of the backend but mirrors the
optimization draft, response, SSE payload, and location models used by the
server.


## Event Drip Feed Note


The event drip feed is a LIFO queue that stores incoming events.
On a set interval, it releases an event into `EventSource`s event handlers.

The purpose of this is to slow down the rate of displayed events on the web page to a human-parsable level.
Without this, most typical optimization problems submitted would be finished in a fraction of a second.

This would not be used if the web app were not demonstration of a genetic algorithm and a learning project.


