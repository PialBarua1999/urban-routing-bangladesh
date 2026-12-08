"""Capacitated soft-window OR-Tools baseline. Also supports a persistent JSON-lines worker."""
import json
import sys
from ortools.constraint_solver import pywrapcp, routing_enums_pb2


def solve(p):
    orders, caps = p["orders"], p["caps"]
    size = len(orders) + 1
    manager = pywrapcp.RoutingIndexManager(size, len(caps), 0)
    model = pywrapcp.RoutingModel(manager)
    idx = manager.IndexToNode
    def transit(i, j):
        a, b = idx(i), idx(j)
        return round(100 * (p["times"][a][b] + (orders[a-1]["service"] if a else 0)))
    def cost(i, j):
        a, b = idx(i), idx(j)
        return round(100 * p["costs"][a][b])
    model.SetArcCostEvaluatorOfAllVehicles(model.RegisterTransitCallback(cost))
    demand = model.RegisterUnaryTransitCallback(lambda i: orders[idx(i)-1]["demand"] if idx(i) else 0)
    model.AddDimensionWithVehicleCapacity(demand, 0, caps, True, "Load")
    model.AddDimension(model.RegisterTransitCallback(transit), 100000, 1000000, True, "Time")
    clock = model.GetDimensionOrDie("Time")
    for vehicle in range(len(caps)):
        model.SetFixedCostOfVehicle(100*p["tour_cost"], vehicle)
    for j, order in enumerate(orders, 1):
        i = manager.NodeToIndex(j)
        clock.CumulVar(i).SetMin(100*max(0, order["earliest"]-p["now"]))
        clock.SetCumulVarSoftUpperBound(i, 100*max(0, order["due"]-p["now"]), p["tardy_weight"])
        model.AddDisjunction([i], 100*p["unserved_weight"])
    params = pywrapcp.DefaultRoutingSearchParameters()
    params.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PARALLEL_CHEAPEST_INSERTION
    params.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GREEDY_DESCENT
    params.solution_limit = 12
    solution = model.SolveWithParameters(params)
    if not solution:
        raise RuntimeError("No assignment returned, including the all-dropped assignment")
    routes = []
    for vehicle in range(len(caps)):
        i = model.Start(vehicle)
        route = []
        while not model.IsEnd(i):
            if idx(i):
                route.append(idx(i)-1)
            i = solution.Value(model.NextVar(i))
        routes.append(route)
    return routes


if __name__ == "__main__":
    for line in sys.stdin:
        print(json.dumps(solve(json.loads(line))), flush=True)
