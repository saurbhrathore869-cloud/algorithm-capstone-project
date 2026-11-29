# Capstone Report - Intelligent Courier Planning System

**Course:** Algorithms lab, Capstone Assignment (100 marks)
**Deliverable:** Python prototype that generates an ordered delivery route and an
optimised packing plan from a list of parcels and delivery points.

---

## 1. Summary

The prototype integrates four algorithm families covered in the lab:

- **Sorting:** a stable merge sort orders parcels by urgency.
- **Dynamic programming:** a 0/1 knapsack chooses the highest-priority set of
  parcels that fits each vehicle trip.
- **Graph algorithms:** a customer graph is built, and Dijkstra's algorithm
  computes shortest paths between stops.
- **Approximation:** a nearest-neighbour heuristic approximates the travelling
  salesman tour that serves each trip.

All 20 automated tests pass. Benchmarks cover runtime on inputs up to 400
parcels, and route quality against the exact optimum on 60 small instances.

---

## 2. Phase 1 - Problem design and planning

The design is in `DESIGN.md`. In brief: parcels carry weight, priority, deadline
and location; delivery points are nodes in a sparse geometric graph; each step
uses one algorithm from the lab, and the output of one step feeds the next
(sorting → knapsack → shortest paths → route).

| Step | Algorithm | Justification |
|---|---|---|
| Urgency ordering | Merge sort | O(n log n) in every case; stable |
| Packing | 0/1 knapsack (DP) | exact for the priority objective |
| Connectivity | k-NN graph + Prim's MST | sparse and always connected |
| Distances | Dijkstra | exact for non-negative weights |
| Delivery order | Nearest neighbour | fast heuristic for an NP-hard problem |

---

## 3. Phase 2 - Package prioritisation and box filling

**Sorting.** `courier_planner/sorting.py` implements top-down merge sort with a
composite key: earlier deadline first, then higher priority, then id. The
implementation is stable, and the test suite checks it against Python's
built-in `sorted` on 200 random lists.

**Dynamic programming.** `courier_planner/packing.py` implements the knapsack
recurrence

> dp[i][w] = max(dp[i−1][w], dp[i−1][w − wᵢ] + pᵢ)

and backtracks through the table to recover the chosen parcels. The table is
returned so it can be inspected or reported. On 150 random small instances the
result matches an exhaustive search over all subsets.

**Multi-trip packing.** Because one vehicle may not carry every parcel, the
knapsack is solved again on the parcels that remain, until none are left.
Parcels heavier than the vehicle are listed as unassignable.

---

## 4. Phase 3 - Route maker and graph processing

**Customer graph.** `courier_planner/graph.py` links each location to its *k*
nearest neighbours and adds a minimum spanning tree built with Prim's
algorithm. The test suite confirms that a 60-location graph is connected.

**Shortest paths.** Dijkstra's algorithm uses a binary heap. For each trip, one
run from every stop gives a distance matrix. The shortest-path tests use a
textbook example, where the correct answer is S→B→A→T with length 11.

**Route.** `courier_planner/routing.py` builds the tour with the
nearest-neighbour rule, starting and ending at the depot. Each leg is then
expanded into the real node path through the graph, so the output includes the
full route, not only the stop order.

---

## 5. Phase 4 - Performance testing and optimisation

### 5.1 Runtime (`results/benchmark.csv`, `results/runtime.svg`)

Best of three runs, in seconds, on random instances (`benchmark.py`):

| n | sort | knapsack | packing plan | graph build | distance matrix | nearest neighbour |
|---:|---:|---:|---:|---:|---:|---:|
| 25 | 0.000047 | 0.000732 | 0.001258 | 0.000544 | 0.000786 | 0.000043 |
| 50 | 0.000067 | 0.001140 | 0.003001 | 0.001234 | 0.003584 | 0.000161 |
| 100 | 0.000175 | 0.002241 | 0.009422 | 0.005087 | 0.011960 | 0.000608 |
| 200 | 0.000368 | 0.004264 | 0.038335 | 0.027579 | 0.054034 | 0.002520 |
| 400 | 0.000759 | 0.008530 | 0.132745 | 0.071674 | 0.223107 | 0.015704 |

**Observations**

- Sorting is the cheapest step, as expected for O(n log n).
- The knapsack grows roughly linearly here because the capacity is fixed at 300
  kg. Its cost is O(n·W), so it would grow with capacity.
- The packing plan is the total cost of repeated knapsacks over several trips.
  Its growth is steeper than a single knapsack because each trip re-runs the DP
  on the remaining parcels.
- The distance matrix dominates the route stage. It runs one Dijkstra per stop,
  so its cost grows roughly as n · (E log V). Nearest-neighbour itself is
  O(n²) and remains small for these sizes.

**Suggested optimisations (implemented or noted)**

1. The distance matrix is computed once per trip, not once per candidate
   route. Reusing a single matrix avoids repeated Dijkstra runs.
2. The k-NN graph keeps edges near O(n·k), which is why graph construction is
   much cheaper than a complete graph would be.
3. For larger capacities, weights can be scaled down or the DP table reduced to
   a rolling array. The table is kept in full here so that it can be reported.
4. For more than about 400 stops, a 2-opt pass over the nearest-neighbour tour
   would improve route quality at a small extra cost. It is not implemented.

### 5.2 Route quality (`results/quality.csv`)

The nearest-neighbour route was compared against the brute-force optimum on 60
random instances with 4 to 9 stops.

| Stops | Mean ratio (NN ÷ optimal) | Worst ratio |
|---:|---:|---:|
| 4 | 1.033 | 1.113 |
| 5 | 1.077 | 1.212 |
| 6 | 1.075 | 1.233 |
| 7 | 1.071 | 1.196 |
| 8 | 1.102 | 1.217 |
| 9 | 1.111 | 1.244 |

Across all 60 instances the mean ratio is 1.078 and the worst is 1.244. The
heuristic therefore stays within about 25 % of the optimum on these instances,
and its average gap is about 8 %. The route is usually good but not optimal.

### 5.3 Testing

Twenty unit and end-to-end tests cover:

- the sort against the built-in `sorted`, including stability;
- the knapsack against brute force on random instances;
- trip packing, including capacity and oversized parcels;
- Dijkstra on a textbook example and on unreachable targets;
- graph connectivity;
- the tour visiting each stop exactly once, never beating the optimum, and
  expanding to a valid walk;
- the full pipeline on the sample data, and input validation.

Run them with `python -m unittest discover -s tests -v`.

---

## 6. Demonstration

Input: `sample_data/sample.json`, which has 10 parcels, 9 locations and a vehicle
capacity of 20 kg.

```
$ python -m courier_planner sample_data/sample.json
Parcels in urgency order: P9, P3, P1, P6, P4, P2, P7, P5, P8, P10
Customer graph edges: 21

--- Trip 1 ---
Packing plan:
  P9       4 kg  priority   9  deadline   1 h  -> A
  P1       5 kg  priority   9  deadline   2 h  -> A
  P6       2 kg  priority   8  deadline   2 h  -> F
  P4       3 kg  priority  10  deadline   3 h  -> D
  P2       4 kg  priority   7  deadline   4 h  -> B
  Load 18 / 20 kg, priority total 43
Delivery route (stop order): HUB -> A -> F -> D -> B -> HUB
Route length: 30.81

--- Trip 2 ---
  P7 (9 kg) -> G, P5 (6 kg) -> E, P10 (5 kg) -> B   Load 20 / 20 kg
Delivery route (stop order): HUB -> B -> G -> E -> HUB
Route length: 30.51

--- Trip 3 ---
  P3 (8 kg) -> C, P8 (7 kg) -> H   Load 15 / 20 kg
Delivery route (stop order): HUB -> C -> H -> HUB
Route length: 28.592
```

Reading the output:

- Each trip is within capacity. Trip 1 carries 18 kg of the 20 kg limit.
- Every parcel is assigned exactly once.
- Each route starts and ends at the depot and visits each stop once. The full
  path in `results/plan.json` lists every intermediate node.

**Limitation shown by the demo.** Parcel P3 has a 1-hour deadline but is
delivered on trip 3, because the knapsack maximises priority and P3's priority
(5) is lower than the others. This is a real gap between the objective and the
deadline requirement. Section 7 proposes a fix.

---

## 7. Limitations and future work

1. **Deadlines are not in the knapsack objective.** An urgent low-priority
   parcel can be left for a later trip, as P3 is above. One fix is to add an
   urgency bonus to each parcel's value, or to force parcels whose deadline
   falls before a trip's expected finish onto the earliest trip.
2. **Euclidean distances.** Real road networks need road-level graphs. The
   graph module already accepts any node set, so roads can be added as edges.
3. **Nearest neighbour is approximate.** A 2-opt or Christofides step would
   narrow the gap shown in section 5.2.
4. **Single vehicle.** Several vehicles would need a partitioning step before
   the knapsack.
5. **Static planning.** Parcels arriving during the day would need a re-plan.

---

## 8. Project structure and how to run

```
courier_planner/
├── courier_planner/   the package (one module per phase)
├── tests/             20 unit and end-to-end tests
├── sample_data/       example problem
├── benchmark.py       runtime and quality measurements
├── results/           CSV and SVG benchmark outputs, sample plan JSON
├── DESIGN.md          Phase 1 design
├── README.md          usage
└── REPORT.md          this report
```

```bash
python -m courier_planner sample_data/sample.json
python -m unittest discover -s tests -v
python benchmark.py
```

The project uses only the Python standard library (Python 3.9+), so it runs
with no installation.

---

## 9. Originality and submission

The code, tests and benchmark were written for this assignment. Algorithms are
standard textbook methods (merge sort, 0/1 knapsack, Dijkstra, Prim, nearest
neighbour), each cited by name in the source files.

Submit the GitHub repository link together with the final demonstration output
and `results/` folder, as the rubric requires.
