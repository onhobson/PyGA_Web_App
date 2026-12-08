import pytest
from pydantic import ValidationError

from app.models.location import Coordinates, LocationDraft, Location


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


def test_location_draft_accepts_address_and_name_without_coordinates():
    location = LocationDraft(name="Home", address="123 Main St, Detroit, MI")

    assert location.name == "Home"
    assert location.address == "123 Main St, Detroit, MI"
    assert location.coordinates is None


def test_location_accepts_address_and_name_with_coordinates():
    location = LocationDraft(name="Home", address="123 Main St, Detroit, MI", coordinates={"lng": -83.02, "lat": 42.33}) # type: ignore

    assert location.name == "Home"
    assert location.address == "123 Main St, Detroit, MI"
    assert location.coordinates == Coordinates(lng=-83.02, lat=42.33)


@pytest.mark.parametrize(
    "values",
    [
        {"name": "", "address": "123 Main St"},
        {"name": "Home", "address": ""},
    ],
)
def test_location_draft_rejects_empty_name_or_address(values):
    with pytest.raises(ValidationError):
        LocationDraft(**values)


def test_location_accepts_id_and_coordinates():
    location = Location(id=1, name="Home", address="123 Main St, Detroit, MI", coordinates={"lng": -83.02, "lat": 42.33}) # type: ignore

    assert location.id == 1
    assert location.name == "Home"
    assert location.address == "123 Main St, Detroit, MI"
    assert location.coordinates == Coordinates(lng=-83.02, lat=42.33)


def test_location_rejects_missing_id():
    with pytest.raises(ValidationError):
        Location(name="Home", address="123 Main St, Detroit, MI", coordinates={"lng": -83.02, "lat": 42.33}) # type: ignore

def test_location_rejects_missing_coordinates():
    with pytest.raises(ValidationError):
        Location(id=1, name="Home", address="123 Main St, Detroit, MI") # type: ignore
