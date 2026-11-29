"""Phase 3b - delivery route.

The delivery route is a Travelling Salesman tour that starts and ends at the
depot. TSP is NP-hard, so the planner uses the nearest-neighbour heuristic,
which runs in O(n^2) time on the distance matrix. For small instances a
brute-force optimum is also provided, so the approximation quality can be
measured.
"""

import itertools
import math
from typing import Dict, List, Sequence, Tuple

from .graph import Graph


def distance_matrix(graph: Graph, stops: Sequence[str]) -> Dict[Tuple[str, str], float]:
    """Shortest-path distance between every ordered pair of stops (one Dijkstra per stop)."""
    matrix = {}
    for s in stops:
        dist, _ = graph.dijkstra(s)
        for t in stops:
            matrix[(s, t)] = dist.get(t, math.inf)
    return matrix


def nearest_neighbour_tour(matrix, depot: str, stops: Sequence[str]):
    """Greedy tour depot -> ... -> depot. Returns (tour, total_length)."""
    unvisited = sorted(set(stops) - {depot})
    tour = [depot]
    total = 0.0
    current = depot
    while unvisited:
        nxt = min(unvisited, key=lambda s: matrix[(current, s)])
        total += matrix[(current, nxt)]
        tour.append(nxt)
        unvisited.remove(nxt)
        current = nxt
    total += matrix[(current, depot)]
    tour.append(depot)
    return tour, total


def optimal_tour_bruteforce(matrix, depot: str, stops: Sequence[str]):
    """Exact optimum by trying every ordering. Only feasible for about 9 stops."""
    others = sorted(set(stops) - {depot})
    best_tour, best_len = None, math.inf
    for perm in itertools.permutations(others):
        order = [depot, *perm, depot]
        length = sum(matrix[(order[i], order[i + 1])] for i in range(len(order) - 1))
        if length < best_len:
            best_len, best_tour = length, order
    return best_tour, best_len


def expand_route(graph: Graph, tour: Sequence[str]) -> List[str]:
    """Turn a stop-level tour into the full node path through the customer graph."""
    full = [tour[0]]
    for a, b in zip(tour, tour[1:]):
        _, leg = graph.shortest_path(a, b)
        full.extend(leg[1:])
    return full
