"""Pipeline that ties all phases together."""

from .graph import build_customer_graph
from .models import load_problem
from .packing import plan_packing
from .routing import distance_matrix, expand_route, nearest_neighbour_tour
from .sorting import sort_parcels


def plan(data: dict) -> dict:
    """Run the full planner on a parsed problem description and return a result dict."""
    depot, locations, parcels, capacity, k = load_problem(data)

    # Phase 2a: urgency order.
    ordered = sort_parcels(parcels)

    # Phase 2b: packing plan (one knapsack per trip).
    trips, unassignable = plan_packing(ordered, capacity)

    # Phase 3: customer graph, then one route per trip.
    graph = build_customer_graph(locations, k=k)
    trip_results = []
    for number, trip in enumerate(trips, start=1):
        stop_ids = []
        for parcel in trip:                       # urgency order
            if parcel.location != depot and parcel.location not in stop_ids:
                stop_ids.append(parcel.location)
        matrix = distance_matrix(graph, [depot, *stop_ids])
        tour, length = nearest_neighbour_tour(matrix, depot, stop_ids)
        trip_results.append({
            "trip": number,
            "parcels": [
                {
                    "id": p.id,
                    "weight": p.weight,
                    "priority": p.priority,
                    "deadline": p.deadline,
                    "location": p.location,
                }
                for p in trip
            ],
            "load_kg": sum(p.weight for p in trip),
            "capacity_kg": capacity,
            "priority_total": sum(p.priority for p in trip),
            "stop_order": tour,
            "route_length": round(length, 3),
            "full_path": expand_route(graph, tour),
        })

    return {
        "depot": depot,
        "sorted_parcel_ids": [p.id for p in ordered],
        "trips": trip_results,
        "unassignable_parcel_ids": [p.id for p in unassignable],
        "graph_edges": sum(len(v) for v in graph.adj.values()) // 2,
    }
