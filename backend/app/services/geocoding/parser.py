from app.core.exceptions import InvalidAddressError, InvalidAddressErrorGroup
from app.models.problem import OptimizationProblem, OptimizationProblemDraft
from app.models.location import Location
from app.services.geocoding import GeocodingService

import asyncio
import httpx2


async def parse_addresses(
    problem: OptimizationProblemDraft
) -> OptimizationProblem:
    '''
    Geocodes all addresses in problem.locations using GeocodingService.

    Args:
        problem (OptimizationProblem): Optimization problem data
    Returns:
        OptimizationProblem: Updated problem with geocoded coordinates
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

        locations: list[Location] = [
            Location(**loc.model_dump(), id=i) for i, loc in enumerate(problem.locations)
        ]

        return OptimizationProblem(
            **problem.model_dump(exclude={"locations"}),
            locations=locations
        )
