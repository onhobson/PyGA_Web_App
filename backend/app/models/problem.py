from app.models.config import OptimizationConfig
from app.models.location import Location, LocationDraft
from app.models.operators import Operators, CrossoverOperator, MutateOperator
from app.models.terminators import TerminationPolicy

from typing import Literal

from pydantic import BaseModel, Field, model_validator


class OptimizationProblemBase(BaseModel):
    cost_metric:        Literal["distance", "duration"]       = "distance"
    cost_matrix:        list[list[float]] | None              = None
    config:             OptimizationConfig                    = Field(default_factory=OptimizationConfig)
    termination_policy: TerminationPolicy                     = Field(default_factory=TerminationPolicy)
    operators:          Operators                             = Field(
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


class OptimizationProblemDraft(OptimizationProblemBase):
    locations: list[LocationDraft] = Field(min_length=2)

    @model_validator(mode="after")
    def validate_matrix(self):
        if self.cost_matrix:
            if len(self.cost_matrix) != len(self.locations):
                raise ValueError("cost_matrix length must match the length of locations")

            if any([len(row) != len(self.cost_matrix) for row in self.cost_matrix]):
                raise ValueError("cost_matrix must be square")

        return self


class OptimizationProblem(OptimizationProblemBase):
    locations: list[Location] = Field(min_length=2, frozen=True)
