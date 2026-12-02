from app.models.config import OptimizationConfig
from app.models.location import Location
from app.models.operators import Operators, CrossoverOperator, MutateOperator
from app.models.terminators import TerminationPolicy

from typing import Literal

from pydantic import BaseModel, Field


class OptimizationProblem(BaseModel):
    locations:          list[Location]                  = Field(min_length=3)
    cost_metric:        Literal["distance", "duration"] = "distance"
    config:             OptimizationConfig              = Field(default_factory=OptimizationConfig)
    termination_policy: TerminationPolicy               = Field(default_factory=TerminationPolicy)
    operators:          Operators                       = Field(
        default_factory=lambda: Operators(
            crossover=[
                CrossoverOperator(type="alternating_edge", weight=1.0),
                CrossoverOperator(type="order", weight=1.0),
            ],
            mutate=[
                MutateOperator(type="insert", weight=1.0),
                MutateOperator(type="swap", weight=1.0),
            ],
        )
        )
