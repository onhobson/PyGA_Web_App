from app.core.exceptions import ServiceError
from app.models.geojson import GeoJSONGeometry, GeoJSONObject
from app.models.location import Coordinates

import httpx2
import os

from pydantic import ValidationError
from typing import Literal


class RoutingService:
    '''Facilitates connection to external routing API. Performs cost matrix creation (duration/distance) and creating a GeoJSON route from coordinates'''
    def __init__(self, client: httpx2.AsyncClient) -> None:
        self.client   = client
        self.base_url = os.getenv("OSRM_BASE_URL")


    async def get_cost_matrix(
        self, 
        coordinates: list[Coordinates], 
        cost_metric: Literal["distance", "duration"]
    ) -> list[list[float]]:
        '''
        Calls external API to get a cost matrix of either distance or duration (travel time) between every coordinate in the supplied list.

        Args:
            coordinates (list[Coordinates]): List of Coordinates to calculate cost matrix for   
            cost_metric (Literal["distance", "duration"]): Cost metric to use for matrix calculation. Either "distance" or "duration".
        Returns:
            list[list[float]]: A square matrix of costs between each pair of coordinates.
        Raises:
            ServiceError: If the external service fails or returns an unexpected response.
        '''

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


    async def route(
        self, 
        coordinates: list[Coordinates]
    ) -> GeoJSONObject:
        '''
        Calls external API to get a GeoJSON route between the supplied coordinates.

        Args:
            coordinates (list[Coordinates]): List of Coordinates to create a route for
        Returns:
            GeoJSONObject: A GeoJSON object representing the route between the coordinates. 
        Raises:
            ServiceError: If the external service fails or returns an unexpected response.
        '''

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
        '''
        Creates a coordinate path string in the format required by the OSRM API.

        Args:
            coordinates (list[Coordinates]): List of Coordinates to create a path for.

        Returns:
            str: A semicolon-separated string of coordinate pairs.
        '''
        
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
        '''
        Makes a GET request to the external API.

        Args:
            url (str): The API endpoint URL.
            params (dict): Query parameters for the request.
        Returns:
            dict: The JSON response from the API.
        Raises:
            ServiceError: If the request fails or the response is invalid.
        '''
        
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
