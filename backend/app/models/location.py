from pydantic import BaseModel, FiniteFloat


class Coordinates(BaseModel):
    lng: FiniteFloat
    lat: FiniteFloat


# Represents one stop on a route. 
class Location(BaseModel):
    # name
    # address
    # coordinates
    ...
