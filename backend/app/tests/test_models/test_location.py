import pytest
from pydantic import ValidationError

from app.models.location import Coordinates, Location


@pytest.mark.parametrize(
    "values",
    [
        {"lng": -180, "lat": -90},
        {"lng": 180, "lat": 90},
        {"lng": -83.02, "lat": 42.33},
    ],
)
def test_coordinates_accepts_valid_values(values):
    coordinates = Coordinates(**values)

    assert coordinates.lng == values["lng"]
    assert coordinates.lat == values["lat"]


@pytest.mark.parametrize(
    "values",
    [
        {"lng": -180.01, "lat": 0},
        {"lng": 180.01, "lat": 0},
        {"lng": 0, "lat": -90.01},
        {"lng": 0, "lat": 90.01},
    ],
)
def test_coordinates_rejects_out_of_range_values(values):
    with pytest.raises(ValidationError):
        Coordinates(**values)


@pytest.mark.parametrize(
    "values",
    [
        {"lat": 0},
        {"lng": 0},
    ],
)
def test_coordinates_requires_both_values(values):
    with pytest.raises(ValidationError):
        Coordinates(**values)


def test_location_accepts_address_and_optional_name():
    location = Location(name="Home", address="123 Main St, Detroit, MI")

    assert location.name == "Home"
    assert location.address == "123 Main St, Detroit, MI"
    assert location.coordinates is None


def test_location_accepts_coordinates_without_name():
    location = Location(coordinates={"lng": -83.02, "lat": 42.33}) # type: ignore

    assert location.name is None
    assert location.address is None
    assert location.coordinates == Coordinates(lng=-83.02, lat=42.33)


@pytest.mark.parametrize(
    "values",
    [
        {},
        {"name": "Home"},
    ],
)
def test_location_requires_exactly_one_location_source(values):
    with pytest.raises(ValidationError, match="Provide exactly one of address or coordinates"):
        Location(**values)


def test_location_rejects_both_location_sources():
    with pytest.raises(ValidationError, match="Provide exactly one of address or coordinates"):
        Location(address="123 Main St", coordinates={"lng": 0, "lat": 0}) # type: ignore


@pytest.mark.parametrize(
    "values",
    [
        {"name": "", "address": "123 Main St"},
        {"name": "Home", "address": ""},
    ],
)
def test_location_rejects_empty_name_or_address(values):
    with pytest.raises(ValidationError):
        Location(**values)
