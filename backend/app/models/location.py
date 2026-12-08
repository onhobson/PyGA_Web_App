from pydantic import BaseModel, Field, ConfigDict


class Coordinates(BaseModel):
    lng: float = Field(ge=-180, le=180)
    lat: float = Field(ge=-90, le=90)
    
    model_config = ConfigDict(frozen=True)


# Represents one stop on a route. 
class LocationBase(BaseModel):
    name:         str | None         = Field(default=None, min_length=1)
    address:      str                = Field(min_length=1)

class LocationDraft(LocationBase):
    coordinates:  Coordinates | None = None

class Location(LocationBase):
    id:           int
    coordinates:  Coordinates

    model_config = ConfigDict(frozen=True)
