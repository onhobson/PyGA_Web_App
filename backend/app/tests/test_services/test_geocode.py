import pytest
import httpx2

from app.core.exceptions import ServiceError
from app.models.location import Coordinates, LocationDraft
from app.services.geocoding import GeocodingService


@pytest.fixture
def mock_transport():
    LNG = -83.02
    LAT = 42.33
    
    requests = []
    def handler(request):
        requests.append(request)
        return httpx2.Response(
            status_code=200,
            json=[{"lat": LAT, "lon": LNG}]
        )
    transport = httpx2.MockTransport(handler)

    return {
        "lng": LNG,
        "lat": LAT,
        "requests": requests,
        "transport": transport
    }

@pytest.fixture
def nominatim_env(monkeypatch):
    url = "http://test.url.com/"
    monkeypatch.setenv("NOMINATIM_BASE_URL", url)
    return url


@pytest.mark.asyncio
async def test_geocode_sends_address_and_sets_coordinates(monkeypatch, mock_transport, nominatim_env):
    ADDRESS = "123 Main St, Detroit, MI"

    async with httpx2.AsyncClient(transport=mock_transport["transport"]) as client:
        service = GeocodingService(client)
        location = LocationDraft(address=ADDRESS)

        await service.geocode(location)
    
    assert location.coordinates == Coordinates(
        lng=mock_transport["lng"], lat=mock_transport["lat"]
    )
    assert len(mock_transport["requests"]) == 1
    assert mock_transport["requests"][0].method == "GET"
    assert str(mock_transport["requests"][0].url).startswith(nominatim_env)
    assert mock_transport["requests"][0].url.params["q"] == ADDRESS


@pytest.mark.asyncio
async def test_geocode_skips_with_existing_coordinates(mock_transport):
    async with httpx2.AsyncClient(transport=mock_transport["transport"]) as client:
        service = GeocodingService(client)
        location = LocationDraft(
            address="123 Main Street",
            coordinates=Coordinates(
                lng=mock_transport["lng"], lat=mock_transport["lat"]
        ))

        await service.geocode(location)

    assert location.coordinates == Coordinates(
        lng=mock_transport["lng"], lat=mock_transport["lat"]
    )
    assert len(mock_transport["requests"]) == 0


@pytest.mark.asyncio
async def test_geocode_raises_with_missing_base_url(monkeypatch, mock_transport):
    monkeypatch.delenv("NOMINATIM_BASE_URL", raising=False)

    with pytest.raises(ServiceError) as exc:
        async with httpx2.AsyncClient(transport=mock_transport["transport"]) as client:
            service = GeocodingService(client)
            location = LocationDraft(address="123 Main St, Detroit, MI")

            await service.geocode(location)
    
    assert "NOMINATIM_BASE_URL" in str(exc.value)


@pytest.mark.asyncio
async def test_geocode_raises_with_external_http_status_error(monkeypatch):
    monkeypatch.setenv("NOMINATIM_BASE_URL", "test-url")

    requests = []
    def handler(request):
        requests.append(request)
        return httpx2.Response(status_code=503)
    transport = httpx2.MockTransport(handler)

    with pytest.raises(ServiceError) as exc:
        async with httpx2.AsyncClient(transport=transport) as client:
            service = GeocodingService(client)
            location = LocationDraft(address="123 Main St, Detroit, MI")

            await service.geocode(location)

    assert "error was received" in str(exc.value)
    assert len(requests) == 1


@pytest.mark.asyncio
async def test_geocode_raises_with_request_error(monkeypatch):
    monkeypatch.setenv("NOMINATIM_BASE_URL", "test-url")

    def handler(request):
        raise httpx2.RequestError("Request failed")
    transport = httpx2.MockTransport(handler)

    with pytest.raises(ServiceError) as exc:
        async with httpx2.AsyncClient(transport=transport) as client:
            service = GeocodingService(client)
            location = LocationDraft(address="123 Main St, Detroit, MI")

            await service.geocode(location)

    assert "request failed" in str(exc.value).lower()


@pytest.mark.asyncio
async def test_geocode_raises_with_invalid_json_format(monkeypatch):
    monkeypatch.setenv("NOMINATIM_BASE_URL", "test-url")

    requests = []
    def handler(request):
        requests.append(request)
        return httpx2.Response(
            status_code=200,
            content="invalid-json"
        )
    transport = httpx2.MockTransport(handler)

    with pytest.raises(ServiceError) as exc:
        async with httpx2.AsyncClient(transport=transport) as client:
            service = GeocodingService(client)
            location = LocationDraft(address="123 Main St, Detroit, MI")

            await service.geocode(location)

    assert "invalid JSON" in str(exc.value)
    assert len(requests) == 1


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "json_data, expected_str",
    [
        ([{"something_else": {"lon": 0.0, "lat": 0.0}}], "An external service did not return response in expected format"),
        ([{"lng": 0.0, "lat": 0.0}], "An external service did not return response in expected format"),
        ([{"lon": "letters", "lat": "more_letters"}], "An external service returned invalid coordinates while geocoding"),
        ([{"lon": 555, "lat": 888}], "An external service returned invalid coordinates while geocoding")
    ]
)
async def test_geocode_raises_with_invalid_json_data(monkeypatch, json_data, expected_str):
    monkeypatch.setenv("NOMINATIM_BASE_URL", "test-url")

    requests = []
    def handler(request):
        requests.append(request)
        return httpx2.Response(
            status_code=200,
            json=json_data
        )
    transport = httpx2.MockTransport(handler)

    with pytest.raises(ServiceError) as exc:
        async with httpx2.AsyncClient(transport=transport) as client:
            service = GeocodingService(client)
            location = LocationDraft(address="123 Main St, Detroit, MI")

            await service.geocode(location)

    assert expected_str in str(exc.value)
    assert len(requests) == 1
    
