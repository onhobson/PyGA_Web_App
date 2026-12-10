import type { LineFeature } from "../components/map/RouteMap";
import type { OptimizationLocation } from "./optimization";

export type OptimizationStatus = "idle" | "starting" | "queued" | "preparing" | "running" | "routing" | "completed" | "failed";

export type AnyPayload = 
    | StatusPayload
    | ProgressPayload
    | CompletedPayload
    | ErrorPayload;


export interface StatusPayload {
    status: OptimizationStatus;
}

export interface ProgressPayload {
    route: number[];
    cost: number;
    generation: number;
}

export interface CompletedPayload {
    route: number[];
    route_detailed: OptimizationLocation[];
    cost: number;
    cost_metric: string;
    generation: number;
    route_geometry: LineFeature;
}

export interface ErrorPayload {
    msg: string;
}
