from typing import Literal
from pydantic import BaseModel, Field, FiniteFloat, model_validator


class TerminationCondition(BaseModel):
    type: Literal[
        "none",
        "fitness_threshold",
        "generation_limit",
        "stagnation_limit",
        "any_of",
        "all_of",
    ]

    threshold:  FiniteFloat | None                = None
    limit:      int | None                        = Field(default=None, ge=1)
    margin:     FiniteFloat | None                = Field(default=None, ge=0)
    conditions: list[TerminationCondition] | None = None

    @model_validator(mode="after")
    def validate_condition_fields(self) -> TerminationCondition:
        required_fields = {
            "fitness_threshold": {"threshold"},
            "generation_limit": {"limit"},
            "stagnation_limit": {"limit", "margin"},
            "any_of": {"conditions"},
            "all_of": {"conditions"},
        }
        field_values = {
            "threshold": self.threshold,
            "limit": self.limit,
            "margin": self.margin,
            "conditions": self.conditions,
        }

        # Get fields that are required by the TerminationCondition type
        required = required_fields.get(self.type, set())

        # Ensure that any required field is entered
        missing = [field for field in required if field_values[field] is None]
        if missing:
            raise ValueError(f"{self.type} requires: {', '.join(sorted(missing))}")

        # Ensure that fields that the TerminationCondition type does NOT use are not entered
        unused = [
            field for field, value in field_values.items()
            if field not in required and value is not None
        ]
        if unused:
            raise ValueError(f"{self.type} does not accept: {', '.join(unused)}")

        # Ensure that aggregate conditions have sub-conditions
        if self.type in {"any_of", "all_of"} and not self.conditions:
            raise ValueError(f"{self.type} requires at least one condition")
        
        return self


class TerminationPolicy(BaseModel):
    max_generations: int                  = Field(default=1000, ge=1)
    condition:       TerminationCondition = Field(default_factory=lambda: TerminationCondition(type="none"))
