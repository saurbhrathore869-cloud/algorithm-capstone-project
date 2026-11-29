"""Phase 2b - package prioritisation and box filling.

A single vehicle trip is a 0/1 knapsack problem: each parcel is either loaded
or not, total weight must not exceed the vehicle capacity, and we maximise the
total priority carried. Dynamic programming solves it exactly in O(n * W)
time, where n is the number of parcels and W the capacity.

A full packing plan may need several trips, so `plan_packing` repeatedly
solves the knapsack on the parcels that are still waiting.
"""

from typing import List, Tuple


def knapsack(parcels, capacity: int) -> Tuple[list, int, List[List[int]]]:
    """Exact 0/1 knapsack.

    Returns (chosen_parcels, best_priority_total, dp_table).
    dp_table[i][w] is the best priority achievable with the first i parcels
    and a weight limit of w. It is returned so the report can show it.
    """
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        parcel = parcels[i - 1]
        prev_row = dp[i - 1]
        row = dp[i]
        for w in range(capacity + 1):
            row[w] = prev_row[w]                       # skip parcel i
            if parcel.weight <= w:                     # or take it
                candidate = prev_row[w - parcel.weight] + parcel.priority
                if candidate > row[w]:
                    row[w] = candidate

    # Backtrack to recover which parcels were chosen.
    chosen = []
    w = capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            chosen.append(parcels[i - 1])
            w -= parcels[i - 1].weight
    chosen.reverse()
    return chosen, dp[n][capacity], dp


def plan_packing(sorted_parcels, capacity: int):
    """Split parcels into vehicle trips.

    Each trip is the optimal knapsack over the parcels still waiting, so
    higher-priority parcels are packed first. Parcels heavier than the vehicle
    can never be carried and are reported as unassignable.

    Returns (trips, unassignable), where trips is a list of lists of parcels.
    """
    unassignable = [p for p in sorted_parcels if p.weight > capacity]
    remaining = [p for p in sorted_parcels if p.weight <= capacity]

    trips = []
    while remaining:
        chosen, _, _ = knapsack(remaining, capacity)
        # Every remaining parcel fits the vehicle and has positive priority,
        # so the optimum always contains at least one parcel. This guarantees
        # the loop makes progress.
        chosen_ids = {p.id for p in chosen}
        trips.append(chosen)
        remaining = [p for p in remaining if p.id not in chosen_ids]
    return trips, unassignable
