import pytest
import httpx2

from app.core.exceptions import ServiceError
from app.models.location import Coordinates
from app.services.routing import RoutingService


@pytest.fixture
def coord_list():
    return [
        Coordinates(lng=0, lat=0),
        Coordinates(lng=1, lat=1),
        Coordinates(lng=2, lat=2)
    ]


@pytest.fixture
def cost_matrix():
    return [
        [0, 1, 2],
        [1, 0, 2],
        [1, 2, 0]
    ]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "req_metric, ret_metric",
    [
        ("distance", "distances"), ("duration", "durations")
    ]
)
async def test_router_sends_coordinates_and_returns_matrix(monkeypatch, coord_list, cost_matrix, req_metric, ret_metric):
    monkeypatch.setenv("OSRM_BASE_URL", "https://test.url.com")

    requests = []
    def handler(request):
        requests.append(request)
        return httpx2.Response(
            status_code=200,
            json={ret_metric: cost_matrix}
        )
    transport = httpx2.MockTransport(handler)

    async with httpx2.AsyncClient(transport=transport) as client:
        service = RoutingService(client)

        ret_matrix = await service.get_cost_matrix(coord_list, req_metric)

    assert ret_matrix == cost_matrix
    assert len(requests) == 1
    assert requests[0].method == "GET"
    assert str(requests[0].url).startswith("https://test.url.com")
    assert requests[0].url.params["annotations"] == req_metric



@pytest.mark.asyncio
async def test_router_raises_with_missing_base_url(monkeypatch, coord_list):
    monkeypatch.delenv("OSRM_BASE_URL", raising=False)

    async with httpx2.AsyncClient() as client:
        service = RoutingService(client)

        with pytest.raises(ServiceError) as exc:
            await service.get_cost_matrix(coord_list, "distance")

        assert "OSRM_BASE_URL env variable was not found" in str(exc.value)


@pytest.mark.asyncio
async def test_router_raises_with_less_than_2_coordinates(monkeypatch):
    monkeypatch.setenv("OSRM_BASE_URL", "test-url")

    async with httpx2.AsyncClient() as client:
        service = RoutingService(client)

        with pytest.raises(ServiceError) as exc:
            await service.get_cost_matrix([Coordinates(lng=0, lat=0)], "distance")

        assert "At least 2 coordinates are required" in str(exc.value)


@pytest.mark.asyncio
async def test_router_raises_with_http_error(monkeypatch, coord_list):
    monkeypatch.setenv("OSRM_BASE_URL", "test-url")

    requests = []
    def handler(request):
        requests.append(request)
        return httpx2.Response(
            status_code=500,
            json={"error": "Internal Server Error"}
        )
    transport = httpx2.MockTransport(handler)

    async with httpx2.AsyncClient(transport=transport) as client:
        service = RoutingService(client)

        with pytest.raises(ServiceError) as exc:
            await service.get_cost_matrix(coord_list, "distance")

        assert "error was received" in str(exc.value)


@pytest.mark.asyncio
async def test_router_raises_with_request_error(monkeypatch, coord_list):
    monkeypatch.setenv("OSRM_BASE_URL", "test-url")

    def handler(request):
        raise httpx2.RequestError("Request failed")
    transport = httpx2.MockTransport(handler)

    async with httpx2.AsyncClient(transport=transport) as client:
        service = RoutingService(client)

        with pytest.raises(ServiceError) as exc:
            await service.get_cost_matrix(coord_list, "distance")

        assert "An error occured while requesting OSRM url" in str(exc.value)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "json_data, expected_str",
    [
        ({"invalid": []}, "An external service did not return cost matrix response in expected format"),
        ({"distances": [[0, 1], [1, 0]]}, "An external service returned a non-square or invalid length cost matrix"),
        ({"distances": [[0, 1], [1, 0], [1, 2]]}, "An external service returned a non-square or invalid length cost matrix"),
        ({"distances": [[0, 1, 2], [1, 0, 2], ["letters", 2, 0]]}, "An external service returned an invalid value for the problem's cost matrix")
    ]
)
async def test_router_raises_with_invalid_cost_matrix(monkeypatch, coord_list, json_data, expected_str):
    monkeypatch.setenv("OSRM_BASE_URL", "test-url")

    requests = []
    def handler(request):
        requests.append(request)
        return httpx2.Response(
            status_code=200,
            json=json_data
        )
    transport = httpx2.MockTransport(handler)

    async with httpx2.AsyncClient(transport=transport) as client:
        service = RoutingService(client)

        with pytest.raises(ServiceError) as exc:
            await service.get_cost_matrix(coord_list, "distance")

        assert expected_str in str(exc.value)


@pytest.mark.asyncio
async def test_router_raises_with_invalid_json(monkeypatch, coord_list):
    monkeypatch.setenv("OSRM_BASE_URL", "test-url")

    requests = []
    def handler(request):
        requests.append(request)
        return httpx2.Response(
            status_code=200,
            content="invalid-json"
        )
    transport = httpx2.MockTransport(handler)

    async with httpx2.AsyncClient(transport=transport) as client:
        service = RoutingService(client)

        with pytest.raises(ServiceError) as exc:
            await service.get_cost_matrix(coord_list, "distance")

        assert "invalid JSON" in str(exc.value)

