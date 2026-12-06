import pytest
from pydantic import ValidationError

from app.models.config import OptimizationConfig


def test_optimization_config_uses_defaults():
    config = OptimizationConfig()

    assert config.population_size == 50
    assert config.elite_count == 3
    assert config.tournament_size == 3
    assert config.callback_interval == 25
    assert config.crossover_rate == 0.75


def test_optimization_config_accepts_valid_custom_values():
    config = OptimizationConfig(
        population_size=20,
        elite_count=5,
        tournament_size=10,
        callback_interval=2,
        crossover_rate=0.4,
    )

    assert config.model_dump() == {
        "population_size": 20,
        "elite_count": 5,
        "tournament_size": 10,
        "callback_interval": 2,
        "crossover_rate": 0.4,
    }


@pytest.mark.parametrize(
    "values",
    [
        {"population_size": 1},
        {"elite_count": -1},
        {"tournament_size": 0},
        {"callback_interval": 0},
        {"crossover_rate": -0.01},
        {"crossover_rate": 1.01},
        {"crossover_rate": float("nan")},
        {"crossover_rate": float("inf")},
    ],
)
def test_optimization_config_rejects_out_of_range_field_values(values):
    with pytest.raises(ValidationError):
        OptimizationConfig(**values)


@pytest.mark.parametrize(
    "values, error_message",
    [
        (
            {"population_size": 5, "elite_count": 5},
            "elite_count must be less than population_size",
        ),
        (
            {"population_size": 5, "tournament_size": 6},
            "tournament_size cannot exceed population_size",
        ),
    ],
)
def test_optimization_config_rejects_invalid_population_counts(
    values, error_message
):
    with pytest.raises(ValidationError, match=error_message):
        OptimizationConfig(**values)