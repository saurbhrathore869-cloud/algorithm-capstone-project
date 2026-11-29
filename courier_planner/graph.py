"""Phase 3a - customer graph and shortest paths.

The customer graph is an undirected, weighted graph whose nodes are the depot
and the delivery points. Edge weights are Euclidean distances.

To keep the graph sparse (O(n) edges instead of O(n^2)), each location is
linked to its k nearest neighbours. A minimum spanning tree is then added so
the graph is always connected and every stop can be reached.
"""

import heapq
import math
from typing import Dict, List, Tuple

from .models import Location


class Graph:
    def __init__(self) -> None:
        self.adj: Dict[str, List[Tuple[str, float]]] = {}

    def add_node(self, node: str) -> None:
        self.adj.setdefault(node, [])

    def add_edge(self, a: str, b: str, weight: float) -> None:
        self.add_node(a)
        self.add_node(b)
        self.adj[a].append((b, weight))
        self.adj[b].append((a, weight))

    def dijkstra(self, source: str):
        """Single-source shortest paths with a binary heap.

        Returns (dist, prev): dist[v] is the shortest distance from source to v,
        and prev[v] is v's predecessor on that path. O((V + E) log V).
        """
        dist = {source: 0.0}
        prev: Dict[str, str] = {}
        heap = [(0.0, source)]
        done = set()
        while heap:
            d, u = heapq.heappop(heap)
            if u in done:
                continue
            done.add(u)
            for v, w in self.adj[u]:
                nd = d + w
                if nd < dist.get(v, math.inf):
                    dist[v] = nd
                    prev[v] = u
                    heapq.heappush(heap, (nd, v))
        return dist, prev

    def shortest_path(self, source: str, target: str):
        """Return (distance, [nodes from source to target])."""
        dist, prev = self.dijkstra(source)
        if target not in dist:
            raise ValueError(f"no path from {source} to {target}")
        path = [target]
        while path[-1] != source:
            path.append(prev[path[-1]])
        path.reverse()
        return dist[target], path


def euclidean(a: Location, b: Location) -> float:
    return math.hypot(a.x - b.x, a.y - b.y)


def build_customer_graph(locations: Dict[str, Location], k: int = 6) -> Graph:
    """Sparse geometric graph: k-nearest-neighbour edges plus an MST."""
    pts = list(locations.values())
    n = len(pts)
    graph = Graph()
    for p in pts:
        graph.add_node(p.id)
    if n < 2:
        return graph

    edges = set()

    # k-nearest-neighbour edges.
    for i in range(n):
        neighbours = sorted(
            (euclidean(pts[i], pts[j]), j) for j in range(n) if j != i
        )
        for _, j in neighbours[:k]:
            edges.add(tuple(sorted((i, j))))

    # Prim's algorithm for the minimum spanning tree (connectivity guarantee).
    in_tree = {0}
    best = {j: (euclidean(pts[0], pts[j]), 0) for j in range(1, n)}
    while best:
        j = min(best, key=lambda node: best[node][0])
        _, i = best.pop(j)
        in_tree.add(j)
        edges.add(tuple(sorted((i, j))))
        for m in best:
            d = euclidean(pts[j], pts[m])
            if d < best[m][0]:
                best[m] = (d, j)

    for i, j in edges:
        graph.add_edge(pts[i].id, pts[j].id, euclidean(pts[i], pts[j]))
    return graph
