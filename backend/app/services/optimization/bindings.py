from app.models.problem import OptimizationProblem
from py_ga import RoutingConfig, RoutingOptimizer, RoutingResult, optimize

from collections.abc import Callable


def _optimize(
    problem:     OptimizationProblem,
    callback:    Callable[[list[int], float, int], None]
) -> RoutingResult:
    '''
    Optimizes a routing problem using a genetic algorithm.   
    Calls the C++ genetic algorithm library, ga_cpp, through nanobind. The optimization is performed in a separate thread to avoid blocking the event loop.

    Args:
        problem (OptimizationProblem): The optimization problem to solve.
        callback (Callable[[list[int], float, int], None]): A callback function to be called during optimization.
    Returns:
        RoutingResult: The result of the optimization.
    '''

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
