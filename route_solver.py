from ortools.constraint_solver import routing_enums_pb2, pywrapcp


def solve_route(distance_matrix: list[list[int]], num_vehicles: int = 1, depot: int = 0):
    """
    distance_matrix: 2D list, distance_matrix[i][j] = distance from location i to j.
    Index 0 is always the depot.
    Returns a list of routes (one list of location indices per vehicle).
    """
    manager = pywrapcp.RoutingIndexManager(len(distance_matrix), num_vehicles, depot)
    routing = pywrapcp.RoutingModel(manager)

    def distance_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return distance_matrix[from_node][to_node]

    transit_callback_index = routing.RegisterTransitCallback(distance_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)

    search_params = pywrapcp.DefaultRoutingSearchParameters()
    search_params.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    )

    solution = routing.SolveWithParameters(search_params)
    if not solution:
        return None

    routes = []
    for vehicle_id in range(num_vehicles):
        index = routing.Start(vehicle_id)
        route = []
        while not routing.IsEnd(index):
            route.append(manager.IndexToNode(index))
            index = solution.Value(routing.NextVar(index))
        route.append(manager.IndexToNode(index))  # back to depot
        routes.append(route)

    return routes


if __name__ == "__main__":
    # Toy example: depot + 4 stops, made-up distances
    distance_matrix = [
        [0, 10, 15, 20, 25],
        [10, 0, 35, 25, 30],
        [15, 35, 0, 30, 20],
        [20, 25, 30, 0, 15],
        [25, 30, 20, 15, 0],
    ]
    routes = solve_route(distance_matrix, num_vehicles=1)
    print("Route (by index):", routes)