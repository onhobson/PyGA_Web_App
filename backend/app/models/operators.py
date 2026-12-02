from typing import Literal
from pydantic import BaseModel, Field, FiniteFloat


class Operators(BaseModel):
    crossover: list["CrossoverOperator"] = []
    mutate:    list["MutateOperator"]    = []


class CrossoverOperator(BaseModel):
    type:   Literal["alternating_edge", "edge_recombination", "order"]
    weight: FiniteFloat = Field(ge=0)


class MutateOperator(BaseModel):
    type:   Literal["insert", "inversion", "scramble", "swap"]
    weight: FiniteFloat = Field(ge=0)
