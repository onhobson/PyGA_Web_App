import pytest
from pydantic import ValidationError

from app.models.terminators import TerminationCondition, TerminationPolicy


@pytest.mark.parametrize(
    "values",
    [
        {"type": "none"},
        {"type": "fitness_threshold", "threshold": 10.5},
        {"type": "generation_limit", "limit": 25},
        {"type": "stagnation_limit", "limit": 10, "margin": 0.01},
        {
            "type": "any_of",
            "conditions": [
                {"type": "fitness_threshold", "threshold": 10},
                {"type": "generation_limit", "limit": 25},
            ],
        },
        {
            "type": "all_of",
            "conditions": [{"type": "stagnation_limit", "limit": 5, "margin": 0}],
        },
    ],
)
def test_termination_condition_accepts_valid_type_fields(values):
    condition = TerminationCondition(**values)

    assert condition.type == values["type"]


@pytest.mark.parametrize(
    "values, error_message",
    [
        ({"type": "fitness_threshold"}, "fitness_threshold requires: threshold"),
        ({"type": "generation_limit"}, "generation_limit requires: limit"),
        (
            {"type": "stagnation_limit"},
            "stagnation_limit requires: limit, margin",
        ),
        (
            {"type": "stagnation_limit", "limit": 5},
            "stagnation_limit requires: margin",
        ),
        (
            {"type": "stagnation_limit", "margin": 0.1},
            "stagnation_limit requires: limit",
        ),
        ({"type": "any_of"}, "any_of requires: conditions"),
        ({"type": "all_of"}, "all_of requires: conditions"),
    ],
)
def test_termination_condition_requires_fields_for_type(values, error_message):
    with pytest.raises(ValidationError, match=error_message):
        TerminationCondition(**values)


@pytest.mark.parametrize(
    "values, error_message",
    [
        ({"type": "none", "threshold": 1}, "none does not accept: threshold"),
        (
            {"type": "fitness_threshold", "threshold": 1, "limit": 5},
            "fitness_threshold does not accept: limit",
        ),
        (
            {"type": "generation_limit", "limit": 5, "margin": 0},
            "generation_limit does not accept: margin",
        ),
        (
            {
                "type": "stagnation_limit",
                "limit": 5,
                "margin": 0,
                "conditions": [{"type": "none"}],
            },
            "stagnation_limit does not accept: conditions",
        ),
        (
            {
                "type": "any_of",
                "conditions": [{"type": "none"}],
                "threshold": 1,
            },
            "any_of does not accept: threshold",
        ),
        (
            {
                "type": "all_of",
                "conditions": [{"type": "none"}],
                "limit": 5,
            },
            "all_of does not accept: limit",
        ),
    ],
)
def test_termination_condition_rejects_fields_unused_by_type(values, error_message):
    with pytest.raises(ValidationError, match=error_message):
        TerminationCondition(**values)


@pytest.mark.parametrize("condition_type", ["any_of", "all_of"])
def test_termination_condition_requires_nonempty_aggregate_conditions(condition_type):
    with pytest.raises(
        ValidationError,
        match=f"{condition_type} requires at least one condition",
    ):
        TerminationCondition(type=condition_type, conditions=[])


@pytest.mark.parametrize(
    "values",
    [
        {"type": "unknown"},
        {"type": "generation_limit", "limit": 0},
        {"type": "generation_limit", "limit": -1},
        {"type": "stagnation_limit", "limit": 5, "margin": -0.01},
        {"type": "fitness_threshold", "threshold": float("nan")},
        {"type": "fitness_threshold", "threshold": float("inf")},
        {"type": "stagnation_limit", "limit": 5, "margin": float("nan")},
        {"type": "stagnation_limit", "limit": 5, "margin": float("inf")},
    ],
)
def test_termination_condition_rejects_invalid_values(values):
    with pytest.raises(ValidationError):
        TerminationCondition(**values)


def test_termination_policy_uses_defaults():
    policy = TerminationPolicy()

    assert policy.max_generations == 1000
    assert policy.condition == TerminationCondition(type="none")


def test_termination_policy_accepts_custom_values():
    policy = TerminationPolicy(
        max_generations=50,
        condition={"type": "generation_limit", "limit": 20}, # type: ignore
    )

    assert policy.max_generations == 50
    assert policy.condition == TerminationCondition(type="generation_limit", limit=20)


def test_termination_policy_rejects_nonpositive_max_generations():
    with pytest.raises(ValidationError):
        TerminationPolicy(max_generations=0, condition={"type": "none"}) # type: ignore
