# Phase 1 - Courier Problem Design and Planning

## 1. Problem statement

A courier has a list of parcels, each with a weight, a priority, a deadline and
a delivery point. The courier starts from a depot and has a vehicle with a
fixed weight capacity. The system must produce:

- a **packing plan**: which parcels go on which trip, and
- a **delivery route**: the order of stops for each trip, starting and ending
  at the depot.

The aim is to deliver high-priority, urgent parcels first, to keep each load
within capacity, and to keep the travelled distance short.

## 2. Parcel attributes

| Attribute | Type | Use |
|---|---|---|
| `id` | string | identifier |
| `weight` | positive int (kg) | knapsack constraint |
| `priority` | positive int | knapsack objective |
| `deadline` | int (hours) | sorting key; smaller = more urgent |
| `location` | string | delivery point the parcel goes to |

Delivery points have planar coordinates `(x, y)`. The depot is one of them.

## 3. Graph format

- **Nodes:** the depot and every delivery point.
- **Edges:** undirected, weighted by Euclidean distance.
- **Sparsity:** each node links to its *k* nearest neighbours, and a minimum
  spanning tree is added so the graph stays connected. This gives roughly
  O(k·n) edges rather than O(n²).

## 4. Algorithm selection

| Step | Algorithm | Why | Complexity |
|---|---|---|---|
| Urgency ordering | Merge sort (stable) | guaranteed O(n log n), stable ties | O(n log n) |
| Trip packing | 0/1 knapsack, dynamic programming | exact optimum for priority under a weight limit | O(n·W) per trip |
| Customer graph | k-NN edges + Prim's MST | sparse and connected | O(n² log n) for k-NN as written |
| Shortest paths | Dijkstra with binary heap | non-negative weights, exact | O((V+E) log V) per source |
| Delivery order | Nearest-neighbour TSP | TSP is NP-hard; heuristic is fast | O(s²) for s stops |
| Quality check | Brute-force TSP | exact optimum for small s, used only for measurement | O(s!) |

## 5. How the sorting, knapsack, shortest path and route planning fit together

```
parcels ──► merge sort (urgency) ──► knapsack DP (per trip) ──► trips
                                                                  │
locations ──► customer graph ──► Dijkstra (distance matrix) ◄─────┘
                                       │
                                       ▼
                         nearest-neighbour tour per trip
                                       │
                                       ▼
                       expand tour into full path through graph
```

1. **Sorting** puts the parcels in urgency order. This order breaks ties in the
   knapsack and fixes the sequence in which parcels are reported.
2. **Knapsack** chooses the most valuable set of parcels that fits one trip.
   Remaining parcels go to the next trip, and so on.
3. **Dijkstra** supplies the travel distance between every pair of stops in a
   trip. These distances are the input to the route heuristic.
4. **Route planning** orders the stops of each trip, starting and ending at the
   depot. The stop order is then expanded into the real path through the graph.

## 6. Assumptions and limitations

- Straight-line distances stand in for road distances.
- The knapsack objective is total priority. Deadlines influence the sort order
  and the reporting order, but not directly which parcels are packed. This is
  a known limitation (see REPORT.md, section 6).
- Nearest neighbour is a heuristic, so routes may be longer than optimal.
- All parcels are assumed to be available at the start of planning.
