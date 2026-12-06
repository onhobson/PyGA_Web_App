from app.core.exceptions import ServiceError
from app.models.geojson import GeoJSONGeometry, GeoJSONObject
from app.models.location import Coordinates

import httpx2
import os

from pydantic import ValidationError
from typing import Literal


# Facilitate connection to external routing API. Performs cost matrix creation (duration/distance) and creating a GeoJSON route from coordinates
class RoutingService:
    def __init__(self, client: httpx2.AsyncClient) -> None:
        self.client   = client
        self.base_url = os.getenv("OSRM_BASE_URL")


    # Calls API to get a matrix of either distance or duration (travel time) between every coord in supplied list.
    # cost_metric decides between either distance or duration calculations
    async def get_cost_matrix(
        self, 
        coordinates: list[Coordinates], 
        cost_metric: Literal["distance", "duration"]
    ) -> list[list[float]]:
        if self.base_url is None:
            raise ServiceError(
                message="OSRM_BASE_URL env variable was not found",
                service="internal routing service",
                status_code=404
            )

        coord_path = self._make_coord_path(coordinates)

        # Send GET to OSRM server for matrix data
        payload = await self._make_get_request(
            f"{self.base_url}/table/v1/driving/{coord_path}",
            params={"annotations": cost_metric}
        )

        # Coerce cost matrix from payload
        try:
            # Perform explicit conversions to enforce valid values
            costs: list[list[float]] = [
                [float(val) for val in row] 
                for row in payload[f"{cost_metric}s"]
            ]
        except (KeyError, TypeError) as exc:
            raise ServiceError(
                message=f"An external service did not return cost matrix response in expected format",
                service="osrm"
            ) from exc
        except ValueError as exc:
            raise ServiceError(
                message=f"An external service returned an invalid value for the problem's cost matrix",
                service="osrm"
            ) from exc

        # Verify length and shape of matrix (square)
        if len(costs) != len(coordinates) or any(len(row) != len(coordinates) for row in costs):
            raise ServiceError(
                message="An external service returned a non-square or invalid length cost matrix",
                service="osrm"
            )

        return costs


    # Calls API with a coord list representing a route. Returns GeoJSON representing detailed route waypoints
    async def route(
        self, 
        coordinates: list[Coordinates]
    ) -> GeoJSONObject:
        # Create coord str in format for API call
        coord_path = self._make_coord_path(coordinates)

        # Send GET call to API for route
        payload = await self._make_get_request(
            f"{self.base_url}/route/v1/driving/{coord_path}",
            params={"geometries": "geojson", "overview": "full"}
        )

        # Extract GeoJSON route from JSON response
        try:
            geometry_response = payload["routes"][0]["geometry"]
            geometry = GeoJSONGeometry(
                type=geometry_response["type"],
                coordinates=geometry_response["coordinates"]
            )
            return GeoJSONObject(
                type="Feature",
                properties={},
                geometry=geometry
            )
        except (IndexError, KeyError, TypeError, ValidationError) as exc:
            raise ServiceError(
                message=f"An external service did not return route geometry response in expected format",
                service="osrm"
            ) from exc


    def _make_coord_path(
        self, 
        coordinates: list[Coordinates]
    ) -> str:
        if len(coordinates) <= 1:
            raise ServiceError(
                message="At least 2 coordinates are required to create a cost matrix",
                service="internal routing service",
                status_code=404
            )
        
        return ';'.join([f"{c.lng},{c.lat}" for c in coordinates])


    async def _make_get_request(
        self,
        url:    str,
        params: dict
    ):
        try:
            response = await self.client.get(url, params=params)
            response.raise_for_status()
            return response.json()

        # Handle request/response errors
        except httpx2.HTTPStatusError as exc:
            raise ServiceError(
                message=f"An error was received from an external service",
                service="osrm",
                status_code=exc.response.status_code
            ) from exc
        except httpx2.RequestError as exc:
            raise ServiceError(
                message=f"An error occured while requesting OSRM url",
                service="internal routing service"
            ) from exc
        except ValueError as exc:
            raise ServiceError(
                message=f"An external service returned invalid JSON",
                service="osrm"
            ) from exc
