

# Facilitates connection with external service
# Geocodio is planned to be used
class GeocodingService:
    def __init__(self) -> None:
        # AsyncClient
        # API key
        ...

    # Adds Coordinate to Location if location does not already contain a Coordinate
    def geocode(self, location):
        ...
        # Skip if location as coordinate
        
        # Get location address string
        # Send request to Geocodio
            # Send str
            # Get Response obj (json repr)

        # Extract coordinate fields and add to location
