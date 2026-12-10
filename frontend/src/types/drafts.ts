export interface OptimizationDraft {
    locations: LocationDraft[],
    config: ConfigDraft,
    operators: OperatorsDraft,
    termination_policy: TerminatorDraft,
    cost_metric: string
}

export interface LocationDraft {
    id: number,
    name: string,
    address: string
}

export interface ConfigDraft {
    population_size: number,
    elite_count: number,
    tournament_size: number,
    callback_interval: number,
    crossover_rate: number
}

export interface OperatorsDraft {
    crossover: Array<GaOperator>,
    mutate: Array<GaOperator>
}

export interface TerminatorDraft {
    max_generation: number,
    condition: { type: string } // TODO: Allow condition types
}

export interface GaOperator {
    type: string,
    weight: number
}

export interface GaCondition {
    type: string,
    threshold: number | null,
    limit: number | null,
    margin: number | null,
    conditions: Array<GaCondition> | null,
}
