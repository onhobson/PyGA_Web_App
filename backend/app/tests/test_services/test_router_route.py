import pytest
import httpx2

from app.core.exceptions import ServiceError
from app.models.geojson import GeoJSONGeometry, GeoJSONObject
from app.models.location import Coordinates
from app.services.routing import RoutingService


@pytest.fixture
def coord_list():
    return [
        Coordinates(lng=-83.06426, lat=42.359841),
        Coordinates(lng=-83.062918, lat=42.357447),
    ]


@pytest.fixture
def route_response():
    return {
        "code": "Ok",
        "routes": [
            {
                "geometry": {
                    "type": "LineString",
                    "coordinates": [
                        [-83.06426, 42.359841],
                        [-83.064232, 42.359835],
                        [-83.062918, 42.357447],
                    ],
                }
            }
        ],
        "waypoints": [],
    }


@pytest.mark.asyncio
async def test_route_sends_coordinates_and_returns_geojson(
    monkeypatch, coord_list, route_response
):
    base_url = "https://test.url.com"
    monkeypatch.setenv("OSRM_BASE_URL", base_url)

    requests = []

    def handler(request):
        requests.append(request)
        return httpx2.Response(status_code=200, json=route_response)

    transport = httpx2.MockTransport(handler)

    async with httpx2.AsyncClient(transport=transport) as client:
        service = RoutingService(client)
        result = await service.route(coord_list)

    assert result == GeoJSONObject(
        type="Feature",
        properties={},
        geometry=GeoJSONGeometry(
            type="LineString",
            coordinates=route_response["routes"][0]["geometry"]["coordinates"],
        ),
    )
    assert len(requests) == 1
    assert requests[0].method == "GET"
    assert requests[0].url.path == (
        "/route/v1/driving/-83.06426,42.359841;-83.062918,42.357447"
    )
    assert str(requests[0].url).startswith(base_url)
    assert requests[0].url.params["geometries"] == "geojson"
    assert requests[0].url.params["overview"] == "full"


@pytest.mark.asyncio
@pytest.mark.parametrize("coordinates", [[], [Coordinates(lng=0, lat=0)]])
async def test_route_raises_with_less_than_two_coordinates(monkeypatch, coordinates):
    monkeypatch.setenv("OSRM_BASE_URL", "https://test.url.com")

    async with httpx2.AsyncClient() as client:
        service = RoutingService(client)

        with pytest.raises(ServiceError, match="At least 2 coordinates are required"):
            await service.route(coordinates)


@pytest.mark.asyncio
async def test_route_raises_with_http_error(monkeypatch, coord_list):
    monkeypatch.setenv("OSRM_BASE_URL", "https://test.url.com")

    def handler(request):
        return httpx2.Response(status_code=500, json={"error": "Internal Server Error"})

    transport = httpx2.MockTransport(handler)

    async with httpx2.AsyncClient(transport=transport) as client:
        service = RoutingService(client)

        with pytest.raises(ServiceError, match="error was received"):
            await service.route(coord_list)


@pytest.mark.asyncio
async def test_route_raises_with_request_error(monkeypatch, coord_list):
    monkeypatch.setenv("OSRM_BASE_URL", "https://test.url.com")

    def handler(request):
        raise httpx2.RequestError("Request failed")

    transport = httpx2.MockTransport(handler)

    async with httpx2.AsyncClient(transport=transport) as client:
        service = RoutingService(client)

        with pytest.raises(ServiceError, match="error occured while requesting OSRM url"):
            await service.route(coord_list)


@pytest.mark.asyncio
async def test_route_raises_with_invalid_json(monkeypatch, coord_list):
    monkeypatch.setenv("OSRM_BASE_URL", "https://test.url.com")

    def handler(request):
        return httpx2.Response(status_code=200, content="invalid-json")

    transport = httpx2.MockTransport(handler)

    async with httpx2.AsyncClient(transport=transport) as client:
        service = RoutingService(client)

        with pytest.raises(ServiceError, match="invalid JSON"):
            await service.route(coord_list)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "json_data",
    [
        {},
        {"routes": []},
        {"routes": [{"geometry": {}}]},
        {
            "routes": [
                {"geometry": {"type": "LineString", "coordinates": [1, 2]}}
            ]
        },
    ],
)
async def test_route_raises_with_invalid_route_response(
    monkeypatch, coord_list, json_data
):
    monkeypatch.setenv("OSRM_BASE_URL", "https://test.url.com")

    def handler(request):
        return httpx2.Response(status_code=200, json=json_data)

    transport = httpx2.MockTransport(handler)

    async with httpx2.AsyncClient(transport=transport) as client:
        service = RoutingService(client)

        with pytest.raises(
            ServiceError,
            match="did not return route geometry response in expected format",
        ):
            await service.route(coord_list)

