import type { AnyPayload, OptimizationStatus } from "./payloads";

export interface OptimizationRequest {
    locations: null,
    config: OptimizationConfig,
    operators: OptimizationOperators,
    termination_policy: OptimizationTerminator,
    cost_metric: string
}

export interface OptimizationConfig {
    population_size: number,
    elite_count: number,
    tournament_size: number,
    callback_interval: number,
    crossover_rate: number
}

export interface OptimizationOperators {
    crossover: Array<GaOperator>,
    mutate: Array<GaOperator>
}

export interface GaOperator {
    type: string,
    weight: number
}

export interface OptimizationTerminator {
    max_generation: number,
    condition: GaCondition
}

export interface GaCondition {
    type: string,
    threshold: number | null,
    limit: number | null,
    margin: number | null,
    conditions: Array<GaCondition> | null,
}


export interface OptimizationResponse {
    job: OptimizationJob,
    status: OptimizationStatus,
    events_url: string
}

export interface OptimizationJob {
    job_id: string,
    locations: OptimizationLocation[]
}

export interface OptimizationLocation {
    id: number,
    name: string,
    address: string,
    coordinates: {lng: number, lat: number}
}

export interface OptimizationEvent {
    event: MessageEvent,
    payload: AnyPayload,
}
