# Courier Planner

An intelligent courier planning prototype. Given a list of parcels and delivery
points, it produces:

1. an **ordered packing plan** (which parcels go on which trip), and
2. an **ordered delivery route** for each trip.

It integrates sorting, dynamic programming, graph algorithms (Dijkstra) and an
approximation algorithm (nearest-neighbour TSP). Only the Python standard
library is used, so nothing needs to be installed.

## Requirements

- Python 3.9 or newer

## Project layout

```
courier_planner/
├── courier_planner/
│   ├── __init__.py    package overview
│   ├── __main__.py    command-line interface
│   ├── models.py      Parcel / Location dataclasses and input validation
│   ├── sorting.py     Phase 2a: merge sort by delivery urgency
│   ├── packing.py     Phase 2b: 0/1 knapsack DP, multi-trip packing plan
│   ├── graph.py       Phase 3a: customer graph, Dijkstra, Prim's MST
│   ├── routing.py     Phase 3b: distance matrix, nearest-neighbour TSP, brute force
│   ├── planner.py     pipeline that connects every phase
│   └── report.py      human-readable output
├── tests/             unit and end-to-end tests (unittest)
├── sample_data/
│   └── sample.json    example problem: 10 parcels, 9 locations
├── benchmark.py       Phase 4 runtime and quality measurements
├── results/           benchmark outputs (CSV and SVG)
├── DESIGN.md          Phase 1 design document
└── REPORT.md          final report with results and demonstration
```

## Input format

```json
{
  "depot": "HUB",
  "vehicle_capacity": 20,
  "k": 4,
  "locations": [{"id": "HUB", "x": 0, "y": 0}, {"id": "A", "x": 2, "y": 5}],
  "parcels":   [{"id": "P1", "weight": 5, "priority": 9, "deadline": 2, "location": "A"}]
}
```

| Field | Meaning |
|---|---|
| `depot` | id of the start and end point of every trip |
| `vehicle_capacity` | maximum total weight per trip (kg) |
| `k` | number of nearest neighbours each location links to in the customer graph (optional, default 6) |
| `locations` | delivery points with planar coordinates |
| `parcels` | `weight` and `priority` must be positive integers; `deadline` is in hours (smaller = more urgent) |

## Usage

```bash
# Run the planner on the sample problem
python -m courier_planner sample_data/sample.json

# Also save the raw result as JSON
python -m courier_planner sample_data/sample.json --json results/plan.json

# Run the test suite
python -m unittest discover -s tests -v

# Run the performance and quality benchmarks (writes to results/)
python benchmark.py
```

## How it works

1. **Sort.** Parcels are sorted by urgency: earlier deadline first, then higher
   priority. This uses a hand-written stable merge sort, O(n log n).
2. **Pack.** A single trip is a 0/1 knapsack: maximise total priority subject
   to the vehicle capacity. Dynamic programming solves it exactly in O(n·W).
   Trips are formed by solving the knapsack again on the parcels still waiting.
3. **Graph.** Locations form a sparse undirected graph. Each location links to
   its k nearest neighbours, and a minimum spanning tree (Prim's algorithm)
   guarantees connectivity.
4. **Route.** For each trip, Dijkstra (binary heap) computes shortest distances
   between the depot and the trip's stops. A nearest-neighbour heuristic then
   builds a tour that starts and ends at the depot. The full path through the
   graph is expanded for each leg.

## Limitations

- Distances are straight-line (Euclidean) unless the graph is extended.
- The knapsack maximises priority, not revenue or time savings. Deadlines
  affect the order of parcels, not which parcels are packed.
- The knapsack DP table grows with capacity, so very large capacities need
  weight scaling.
- Nearest neighbour is a heuristic. The benchmark in `REPORT.md` shows how far
  it is from the optimum on small instances.
