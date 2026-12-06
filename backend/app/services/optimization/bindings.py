from app.models.problem import OptimizationProblem
from py_ga import RoutingConfig, RoutingOptimizer, RoutingResult, optimize

from collections.abc import Callable

# Converts Pydantic models into objects defined with nanobind; calls ga_cpp through nanobind
def _optimize(
    problem:     OptimizationProblem,
    callback:    Callable[[list[int], float, int], None]
) -> RoutingResult:
    assert problem.cost_matrix
    
    config = problem.config

    optimizer = RoutingOptimizer(
        cost_matrix=problem.cost_matrix,
        config=RoutingConfig(
            population_size=config.population_size,
            elite_count=config.elite_count,
            tournament_size=config.tournament_size,
            callback_interval=config.callback_interval,
            crossover_rate=config.crossover_rate,
        ),
        operators_json=problem.operators.model_dump_json(),
        terminators_json=problem.termination_policy.model_dump_json(),
    )

    return optimize(optimizer, callback)
