from pydantic import BaseModel


class GeoJSONGeometry(BaseModel):
    type:        str
    coordinates: list[list[float]]


class GeoJSONObject(BaseModel):
    type:       str
    properties: dict
    geometry:   GeoJSONGeometry
