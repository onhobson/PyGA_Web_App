

# Facilitate connection to external routing API. Performs cost matrix creation (duration/distance) and creating a GeoJSON route from coordinates
# osrmroute planned, may change
class RoutingService:
    def __init__(self) -> None:
        # AsyncClient
        # API key
        ...


    # Calls API to get a matrix of either distance or duration (travel time) between every coord in supplied list.
    # cost_metric decides between either distance or duration calculations
    def get_cost_matrix(self, coord_list, cost_metric):
        ...


    # Calls API with a coord list representing a route. Returns GeoJSON representing detailed route waypoints
    def route(self, coord_list):
        ...
