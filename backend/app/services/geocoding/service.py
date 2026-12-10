from app.core.exceptions import InvalidAddressError, ServiceError
from app.models.location import LocationDraft, Coordinates

import httpx2
import os


class GeocodingService:
    '''Facilitates connection to external geocoding API. Performs asynchronous address geocoding.'''
    def __init__(self, client: httpx2.AsyncClient) -> None:
        self.client  = client
        self.base_url = os.getenv("NOMINATIM_BASE_URL")


    # Adds Coordinate to Location if location does not already contain a Coordinate
    async def geocode(self, location: LocationDraft) -> None:
        '''
        Geocodes a Location's address. Updates Location with geocoded coordinates.

        Args:
            location (Location): Location instance to be geocoded. Must contain an address.
        Returns:
            None. Updates Location in place.
        Raises:
            InvalidAddressError: If the address is not recognized by the geocoding service.
            ServiceError: If the geocoding service fails or returns an unexpected response.
        '''
        
        if location.coordinates is not None:
            return
        
        if self.base_url is None:
            raise ServiceError(
                message="NOMINATIM_BASE_URL env variable was not found",
                service="internal geocoding service",
                status_code=404
            )

        # Make GET request to Nominatim for Coordinate data
        try:
            response = await self.client.get(
                f"{self.base_url}/search",
                params={"q": location.address}
            )
            response.raise_for_status()
            payload = response.json()

        # Verify request/response
        except httpx2.HTTPStatusError as exc:
            raise ServiceError(
                message=f"An error was received from an external service",
                service="nominatim",
                status_code=exc.response.status_code
            ) from exc
        except (httpx2.RequestError, ValueError) as exc:
            raise ServiceError(
                message=f"The request failed or returned invalid JSON",
                service="nominatim"
            ) from exc

        # An empty response signals an unrecognized address
        if not payload:
            raise InvalidAddressError(
                name=(location.name if location.name else ""),
                address=response.request.url.params['q']
            )

        # Coerce coordinate data from JSON payload
        try:
            results = payload[0]
            lng, lat = results["lon"], results["lat"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ServiceError(
                message=f"An external service did not return response in expected format",
                service="nominatim"
            ) from exc

        # Add name if user did not supply name
        try:
            if not location.name:
                location.name = results["name"]
        except (KeyError, TypeError) as exc:
            pass # Non-critical error

        # Add coordinate data to supplied Location
        try:
            location.coordinates = Coordinates(lng=float(lng), lat=float(lat))
        except ValueError as exc:
            raise ServiceError(
                message=f"An external service returned invalid coordinates while geocoding",
                service="nominatim"
            ) from exc
