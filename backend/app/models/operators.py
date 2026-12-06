from typing import Literal
from pydantic import BaseModel, Field, FiniteFloat, model_validator


class Operators(BaseModel):
    crossover: list["CrossoverOperator"] = []
    mutate:    list["MutateOperator"]    = []

    @model_validator(mode="after")
    def has_at_least_one_operator(self):
        if len(self.crossover) + len(self.mutate) == 0:
            raise ValueError("At least one operation is required")
        return self

class CrossoverOperator(BaseModel):
    type:   Literal["alternating_edge", "edge_recombination", "order"]
    weight: FiniteFloat = Field(ge=0)


class MutateOperator(BaseModel):
    type:   Literal["insert", "inversion", "scramble", "swap"]
    weight: FiniteFloat = Field(ge=0)
