"""Intelligent courier planning prototype.

Pipeline:
  1. Sorting     - order parcels by delivery urgency (merge sort).
  2. Packing     - 0/1 knapsack dynamic programming, repeated per trip.
  3. Routing     - customer graph, Dijkstra shortest paths, nearest-neighbour TSP.
  4. Reporting   - ordered delivery route and packing plan.
"""

__version__ = "1.0.0"
