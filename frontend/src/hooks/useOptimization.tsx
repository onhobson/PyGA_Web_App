import { useEffect, useRef, useState } from "react";
import { API_BASE_URL, startOptimization } from "../api";
import type { CompletedPayload, OptimizationStatus, ProgressPayload, StatusPayload } from "../types/payloads";
import type { OptimizationEvent, OptimizationLocation } from "../types/optimization";
import type { OptimizationDraft } from "../types/drafts";
import type { LineFeature } from "../components/map/RouteMap";
import useEventDripFeed from "./useEventDripFeed";


export interface OptimizationState {
    status: OptimizationStatus;
    jobId: string | null;

    locations: OptimizationLocation[];

    route: number[];
    cost: number | null;
    generation: number;

    route_geo: LineFeature | null;

    events: OptimizationEvent[];
    error: Event | null;
}

const initialState: OptimizationState = {
    status: "idle",
    jobId: null,

    locations: [],

    route: [],
    cost: null,
    generation: 0,

    route_geo: null,

    events: [],
    error: null,
};

const sampleState: OptimizationState = {
    status: "idle",
    jobId: null,

    locations: [
        {
            id: 0,
            name: "Detroit Institute of Arts",
            address: "5200 Woodward Ave, Detroit, MI 48202",
            coordinates: {lng: -83.064416, lat: 42.359425},
        },
        {
            id: 1,
            name: "Pewabic Pottery",
            address: "10125 E Jefferson Ave, Detroit, MI 48214",
            coordinates: {lng: -82.981658, lat: 42.36212},
        },
        {
            id: 2,
            name: "Historic Fort Wayne",
            address: "6325 W Jefferson Ave, Detroit, MI 48209",
            coordinates: {lng: -83.060485, lat: 42.333726},
        }
    ],

    route: [2, 0, 1],
    cost: null,
    generation: 0,

    route_geo: null,

    events: [
        {
            event: new MessageEvent(
                "status",
                {data: { "status": "routing"}}
            ),
            payload: { "status": "routing"}
        },
        {
            event: new MessageEvent(
                "progress",
                { data: { 
                    "route": [ 1,2,3,4,3,2,1,2,3,4,3,2,1,2,3,4,3,2,1,2,3,4,3,2,1,2,3,4,3,2,1,2,3,4,3,2,1,2,3,4,3,2,1,2,3,4,3,2,1,2,3,4,3,2 ],
                    "cost": 2139,
                    "generation": 10
                }}
            ),
            payload: { 
                "route": [ 1,2,3,4,3,2,1,2,3,4,3,2,1,2,3,4,3,2,1,2,3,4,3,2,1,2,3,4,3,2,1,2,3,4,3,2,1,2,3,4,3,2,1,2,3,4,3,2,1,2,3,4,3,2 ],
                "cost": 2139,
                "generation": 10
            }
        }
    ],
    error: null,
};

/**
 * Manages optimization job lifecycle
 * 
 * Provides state: status, route, events, etc.   
 * Provides actions: start, cancel
 */
export default function useOptimization() {
    const [state, setState] = useState<OptimizationState>(initialState);

    // Maintain active SSE between renders
    const eventSource = useRef<EventSource | null>(null);

    const closeConnection = () => {
        if (eventSource.current) {
            // TODO Send cancel job signal
            eventSource.current.close();
        }
        eventSource.current = null;
    }

    const { addEvent, clearEvents } = useEventDripFeed();

    // Submit an optimization draft to the backend for processing.   
    // Begins SSE streaming.
    const start = async (request: OptimizationDraft) => {
        closeConnection();
        clearEvents();

        // Reset state
        setState({
            ...initialState,
            status: "starting"
        })

        // Submit optimization POST request
        try {
            const response = await startOptimization(request);

            // Receive info
            setState((current) => ({
                ...current,
                status: response.status,
                jobId: response.job.job_id,
                locations: response.job.locations
            }))

            // Open EventSource stream
            eventSource.current = new EventSource(
                new URL(response.events_url, API_BASE_URL)
            );

            // Divert events to handlers; Update corresponding parts of state
            // Note: If removing event drip feed, remove addEvent wrappers from all setState calls

            eventSource.current.addEventListener("status", (event) => {
                const payload = JSON.parse(event.data) as StatusPayload;
                const optimizationEvent = { event, payload };
                addEvent(() => setState((current) => ({
                    ...current,
                    status: payload.status,
                    events: [...current.events, optimizationEvent]
                })));
            });

            eventSource.current.addEventListener("progress", (event) => {
                const payload = JSON.parse(event.data) as ProgressPayload;
                const optimizationEvent = { event, payload };
                addEvent(() => setState((current) => ({
                    ...current,
                    route: payload.route,
                    cost: payload.cost,
                    generation: payload.generation,
                    events: [...current.events, optimizationEvent]
                })));
            });

            eventSource.current.addEventListener("completed", (event) => {
                const payload = JSON.parse(event.data) as CompletedPayload;
                const optimizationEvent = { event, payload };
                addEvent(() => setState((current) => ({
                    ...current,
                    status: "completed",
                    route: payload.route,
                    cost: payload.cost,
                    generation: payload.generation,
                    route_geo: payload.route_geometry,
                    events: [...current.events, optimizationEvent]
                })));
                closeConnection();
            });

            eventSource.current.addEventListener("error", (event) => {
                const optimizationEvent = {
                    event: new MessageEvent(
                        "error", { data: { "msg": event } }
                    ),
                    payload: { msg: String(event) }
                };
                addEvent(() => setState((current) => ({
                    ...current,
                    status: "failed",
                    error: event,
                    events: [...current.events, optimizationEvent]
                })));
                closeConnection();
            });
        }
        catch (error) {
            // If error, log error, allow SSE to attempt auto reconnect
            console.log("Optimization API error:", error);
        }

    }

    const cancel = () => {
        closeConnection();
        clearEvents();
    }

    const reset = () => {
        closeConnection();
        clearEvents();
        setState(initialState);
    }

    return { state, start, cancel, reset };
}
