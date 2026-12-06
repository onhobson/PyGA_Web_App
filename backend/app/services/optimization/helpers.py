from app.core.exceptions import InvalidAddressError, InvalidAddressErrorGroup
from app.models.problem import OptimizationProblem
from app.services.geocoding import GeocodingService

import asyncio
import httpx2


async def parse_addresses(
    problem: OptimizationProblem
):
    '''
    Geocodes all addresses in problem.locations using GeocodingService.
    Updates problem.locations with geocoded coordinates. 

    Args:
        problem (OptimizationProblem): Optimization problem data
    Returns:
        None
    Raises:
        InvalidAddressErrorGroup: If any addresses are invalid, raises an error group containing all invalid addresses
    '''
    async with httpx2.AsyncClient(timeout=15.0) as client:
        geocoder = GeocodingService(client)

        # Geocode all addresses concurrently using asyncio.gather
        results = await asyncio.gather(
            *(geocoder.geocode(loc) for loc in problem.locations),
            return_exceptions=True
        )

        # Check for exceptions in results. If any InvalidAddressError exceptions are found, raise an InvalidAddressErrorGroup containing all invalid addresses. 
        # Otherwise, raise the first exception encountered.
        if exceptions := [exc for exc in results if isinstance(exc, Exception)]:
            if addr_errors := [exc for exc in exceptions if isinstance(exc, InvalidAddressError)]:
                raise InvalidAddressErrorGroup(
                    "The following address(es) were not recognized by the geocoding service",
                    addr_errors
                )
            
            raise exceptions[0]

        # Freeze locations field by converting to tuple (routing relies on fixed indexes)
        problem.locations = tuple(problem.locations)
