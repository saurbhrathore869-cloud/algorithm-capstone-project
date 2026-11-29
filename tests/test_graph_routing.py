import itertools
import math
import random
import unittest

from courier_planner.graph import Graph, build_customer_graph
from courier_planner.models import Location
from courier_planner.routing import (
    distance_matrix,
    expand_route,
    nearest_neighbour_tour,
    optimal_tour_bruteforce,
)


class DijkstraTests(unittest.TestCase):
    def test_textbook_example(self):
        g = Graph()
        for a, b, w in [("S", "A", 7), ("S", "B", 2), ("S", "C", 3),
                        ("B", "A", 3), ("B", "D", 4), ("C", "D", 4),
                        ("D", "T", 5), ("A", "T", 6)]:
            g.add_edge(a, b, w)
        dist, _ = g.dijkstra("S")
        self.assertEqual(dist["A"], 5)
        self.assertEqual(dist["T"], 11)                  # S-B-A-T = 2+3+6
        length, path = g.shortest_path("S", "T")
        self.assertEqual(length, 11)
        self.assertEqual(path, ["S", "B", "A", "T"])
        self.assertEqual(path[0], "S")
        self.assertEqual(path[-1], "T")

    def test_unreachable_raises(self):
        g = Graph()
        g.add_edge("a", "b", 1)
        g.add_node("c")
        with self.assertRaises(ValueError):
            g.shortest_path("a", "c")


class CustomerGraphTests(unittest.TestCase):
    def test_graph_is_connected(self):
        rng = random.Random(5)
        locs = {f"L{i}": Location(f"L{i}", rng.uniform(0, 100), rng.uniform(0, 100))
                for i in range(60)}
        g = build_customer_graph(locs, k=2)
        dist, _ = g.dijkstra("L0")
        self.assertEqual(len(dist), 60)


class TspTests(unittest.TestCase):
    def setUp(self):
        rng = random.Random(9)
        self.locs = {"D": Location("D", 0, 0)}
        for i in range(7):
            self.locs[f"S{i}"] = Location(f"S{i}", rng.uniform(0, 50), rng.uniform(0, 50))
        self.graph = build_customer_graph(self.locs, k=3)
        self.stops = list(self.locs)

    def test_nearest_neighbour_visits_each_stop_once(self):
        m = distance_matrix(self.graph, self.stops)
        tour, _ = nearest_neighbour_tour(m, "D", self.stops)
        self.assertEqual(tour[0], "D")
        self.assertEqual(tour[-1], "D")
        self.assertEqual(sorted(tour[1:-1]), sorted(s for s in self.stops if s != "D"))

    def test_heuristic_never_beats_optimum(self):
        m = distance_matrix(self.graph, self.stops)
        _, nn_len = nearest_neighbour_tour(m, "D", self.stops)
        _, opt_len = optimal_tour_bruteforce(m, "D", self.stops)
        self.assertGreaterEqual(nn_len + 1e-9, opt_len)

    def test_bruteforce_is_truly_optimal_on_square(self):
        locs = {
            "D": Location("D", 0, 0), "A": Location("A", 10, 0),
            "B": Location("B", 10, 10), "C": Location("C", 0, 10),
        }
        g = build_customer_graph(locs, k=3)
        stops = list(locs)
        m = distance_matrix(g, stops)
        _, best = optimal_tour_bruteforce(m, "D", stops)
        self.assertAlmostEqual(best, 40.0)

    def test_expanded_route_is_connected_walk(self):
        m = distance_matrix(self.graph, self.stops)
        tour, _ = nearest_neighbour_tour(m, "D", self.stops)
        full = expand_route(self.graph, tour)
        self.assertEqual(full[0], "D")
        self.assertEqual(full[-1], "D")
        for a, b in zip(full, full[1:]):
            self.assertIn(b, [v for v, _ in self.graph.adj[a]])


if __name__ == "__main__":
    unittest.main()
