from pydantic import BaseModel, Field, FiniteFloat, model_validator


class OptimizationConfig(BaseModel):
    population_size:   int         = Field(default=50, ge=2)
    elite_count:       int         = Field(default=3, ge=0)
    tournament_size:   int         = Field(default=3, ge=1)
    callback_interval: int         = Field(default=25, ge=1)
    crossover_rate:    FiniteFloat = Field(default=0.75, ge=0, le=1)


    @model_validator(mode="after")
    def validate_population_counts(self) -> OptimizationConfig:
        if self.elite_count >= self.population_size:
            raise ValueError("elite_count must be less than population_size")
        
        if self.tournament_size > self.population_size:
            raise ValueError("tournament_size cannot exceed population_size")
        
        return self

