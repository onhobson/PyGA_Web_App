import pytest
from pydantic import ValidationError

from app.models.config import OptimizationConfig
from app.models.location import Location
from app.models.operators import Operators
from app.models.problem import OptimizationProblem
from app.models.terminators import TerminationPolicy


@pytest.fixture
def valid_problem_data():
    return {
        "locations": [
            {"name": "Start", "address": "123 Main St, Detroit, MI"},
            {"name": "Finish", "coordinates": {"lng": -83.02, "lat": 42.33}},
        ]
    }


def test_optimization_problem_builds_nested_defaults(valid_problem_data):
    problem = OptimizationProblem(**valid_problem_data)

    assert problem.cost_metric == "distance"
    assert problem.locations == [
        Location(name="Start", address="123 Main St, Detroit, MI"),
        Location(
            name="Finish",
            coordinates={"lng": -83.02, "lat": 42.33}, # type: ignore
        ),
    ]
    assert problem.config == OptimizationConfig()
    assert problem.termination_policy == TerminationPolicy()
    assert isinstance(problem.operators, Operators)
    assert [operator.type for operator in problem.operators.crossover] == [
        "alternating_edge",
        "order",
    ]
    assert [operator.type for operator in problem.operators.mutate] == [
        "insert",
        "swap",
    ]


def test_optimization_problem_accepts_custom_nested_values(valid_problem_data):
    valid_problem_data.update(
        {
            "cost_metric": "duration",
            "config": {
                "population_size": 20,
                "elite_count": 2,
                "tournament_size": 4,
                "callback_interval": 5,
                "crossover_rate": 0.6,
            },
            "termination_policy": {
                "max_generations": 500,
                "condition": {"type": "generation_limit", "limit": 100},
            },
            "operators": {
                "crossover": [{"type": "edge_recombination", "weight": 0.8}],
                "mutate": [{"type": "inversion", "weight": 0.2}],
            },
        }
    )

    problem = OptimizationProblem(**valid_problem_data)

    assert problem.cost_metric == "duration"
    assert problem.config.population_size == 20
    assert problem.termination_policy.max_generations == 500
    assert problem.termination_policy.condition.type == "generation_limit"
    assert problem.operators.crossover[0].type == "edge_recombination"
    assert problem.operators.mutate[0].type == "inversion"


@pytest.mark.parametrize("locations", [[], [{"address": "123 Main St"}]])
def test_optimization_problem_requires_at_least_two_locations(locations):
    with pytest.raises(ValidationError):
        OptimizationProblem(locations=locations)


def test_optimization_problem_rejects_unsupported_cost_metric(valid_problem_data):
    valid_problem_data["cost_metric"] = "price"

    with pytest.raises(ValidationError):
        OptimizationProblem(**valid_problem_data)


@pytest.mark.parametrize(
    "field, value",
    [
        ("locations", [{"address": "123 Main St"}, {"name": "Missing source"}]),
        ("config", {"population_size": 1}),
        ("termination_policy", {"max_generations": 0}),
        ("operators", {"crossover": [], "mutate": []}),
    ],
)
def test_optimization_problem_rejects_invalid_nested_models(valid_problem_data, field, value):
    valid_problem_data[field] = value

    with pytest.raises(ValidationError):
        OptimizationProblem(**valid_problem_data)
