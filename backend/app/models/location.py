from pydantic import BaseModel, Field, model_validator


class Coordinates(BaseModel):
    lng: float = Field(ge=-90, le=90)
    lat: float = Field(ge=-180, le=180)

    def __str__(self) -> str:
        return f'{self.lng},{self.lat}'


class Address(BaseModel):
    address_line_1: str
    address_line_2: str
    city:           str
    state:          str
    postal_code:    str


# Represents one stop on a route. 
class Location(BaseModel):
    name:         str | None         = Field(default=None, min_length=1)
    address:      str | None         = Field(default=None, min_length=1)
    norm_address: Address | None     = Field(default=None, min_length=1)
    coordinates:  Coordinates | None = None

    @model_validator(mode="after")
    def has_one_location_source(self) -> Location:
        if (self.address is None) == (self.coordinates is None):
            raise ValueError("Provide exactly one of address or coordinates")
        return self
