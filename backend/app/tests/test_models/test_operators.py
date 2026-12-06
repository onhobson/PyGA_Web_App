import pytest
from pydantic import ValidationError

from app.models.operators import CrossoverOperator, MutateOperator, Operators


@pytest.mark.parametrize("operator_type", ["alternating_edge", "edge_recombination", "order"])
@pytest.mark.parametrize("weight", [0, 0.75])
def test_crossover_operator_accepts_supported_types_and_nonnegative_weights(
    operator_type, weight
):
    operator = CrossoverOperator(type=operator_type, weight=weight)

    assert operator.type == operator_type
    assert operator.weight == weight


@pytest.mark.parametrize("operator_type", ["insert", "inversion", "scramble", "swap"])
@pytest.mark.parametrize("weight", [0, 0.75])
def test_mutate_operator_accepts_supported_types_and_nonnegative_weights(
    operator_type, weight
):
    operator = MutateOperator(type=operator_type, weight=weight)

    assert operator.type == operator_type
    assert operator.weight == weight


@pytest.mark.parametrize(
    "model, values",
    [
        (CrossoverOperator, {"type": "unknown", "weight": 1}),
        (MutateOperator, {"type": "unknown", "weight": 1}),
        (CrossoverOperator, {"type": "order", "weight": -0.01}),
        (MutateOperator, {"type": "swap", "weight": -0.01}),
        (CrossoverOperator, {"type": "order", "weight": float("nan")}),
        (MutateOperator, {"type": "swap", "weight": float("inf")}),
    ],
)
def test_operators_rejects_invalid_operator_fields(model, values):
    with pytest.raises(ValidationError):
        model(**values)


@pytest.mark.parametrize(
    "values",
    [
        {"crossover": [{"type": "order", "weight": 1}], "mutate": []},
        {"crossover": [], "mutate": [{"type": "swap", "weight": 0.5}]},
        {
            "crossover": [{"type": "edge_recombination", "weight": 0.7}],
            "mutate": [{"type": "inversion", "weight": 0.3}],
        },
    ],
)
def test_operators_accepts_at_least_one_valid_operator(values):
    operators = Operators(**values)

    assert len(operators.crossover) == len(values["crossover"])
    assert len(operators.mutate) == len(values["mutate"])


def test_operators_rejects_empty_operator_lists():
    with pytest.raises(ValidationError, match="At least one operation is required"):
        Operators()


def test_operators_rejects_invalid_nested_operator():
    with pytest.raises(ValidationError):
        Operators(crossover=[{"type": "unknown", "weight": 1}]) # type: ignore
