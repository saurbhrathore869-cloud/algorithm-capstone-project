"""Phase 4 - performance and quality testing.

Measures the runtime of each major step on random instances of increasing
size, and compares the nearest-neighbour route against the brute-force optimum
on small instances.

Outputs:
    results/benchmark.csv     runtime per step per size
    results/runtime.svg       runtime chart (no third-party libraries)
    results/quality.csv       heuristic vs optimal route length

Run:  python benchmark.py
"""

import csv
import math
import os
import random
import time

from courier_planner.graph import build_customer_graph
from courier_planner.models import Location, Parcel
from courier_planner.packing import knapsack, plan_packing
from courier_planner.routing import (
    distance_matrix,
    nearest_neighbour_tour,
    optimal_tour_bruteforce,
)
from courier_planner.sorting import sort_parcels

OUT = os.path.join(os.path.dirname(__file__), "results")
SIZES = [25, 50, 100, 200, 400]
REPEATS = 3
CAPACITY = 300
K = 6


def make_instance(n, seed):
    rng = random.Random(seed)
    locs = {"DEPOT": Location("DEPOT", 0.0, 0.0)}
    for i in range(n):
        locs[f"L{i}"] = Location(f"L{i}", rng.uniform(0, 100), rng.uniform(0, 100))
    parcels = [
        Parcel(f"P{i}", rng.randint(1, 60), rng.randint(1, 10),
               rng.randint(1, 72), f"L{i}")
        for i in range(n)
    ]
    return locs, parcels


def best_time(fn):
    """Smallest wall-clock time over REPEATS runs, in seconds."""
    times = []
    for _ in range(REPEATS):
        start = time.perf_counter()
        fn()
        times.append(time.perf_counter() - start)
    return min(times)


def runtime_benchmark():
    rows = []
    for n in SIZES:
        locs, parcels = make_instance(n, seed=n)
        stops = [f"L{i}" for i in range(n)]

        t_sort = best_time(lambda: sort_parcels(parcels))
        t_knap = best_time(lambda: knapsack(parcels, CAPACITY))
        t_trips = best_time(lambda: plan_packing(sort_parcels(parcels), CAPACITY))
        t_graph = best_time(lambda: build_customer_graph(locs, k=K))
        graph = build_customer_graph(locs, k=K)
        t_dist = best_time(lambda: distance_matrix(graph, ["DEPOT", *stops]))
        matrix = distance_matrix(graph, ["DEPOT", *stops])
        t_nn = best_time(lambda: nearest_neighbour_tour(matrix, "DEPOT", stops))

        rows.append({
            "n": n,
            "sort_s": round(t_sort, 6),
            "knapsack_s": round(t_knap, 6),
            "packing_plan_s": round(t_trips, 6),
            "graph_build_s": round(t_graph, 6),
            "distance_matrix_s": round(t_dist, 6),
            "nearest_neighbour_s": round(t_nn, 6),
        })
        print(f"n={n:<4} sort={t_sort:.5f}s knapsack={t_knap:.5f}s "
              f"graph={t_graph:.5f}s dijkstra_matrix={t_dist:.5f}s nn={t_nn:.5f}s")
    return rows


def quality_benchmark():
    rows = []
    for n in range(4, 10):              # up to 9 stops -> 8! orderings, feasible
        for seed in range(10):
            locs, _ = make_instance(n, seed=1000 * n + seed)
            graph = build_customer_graph(locs, k=K)
            stops = list(locs)
            matrix = distance_matrix(graph, stops)
            _, nn_len = nearest_neighbour_tour(matrix, "DEPOT", stops)
            _, opt_len = optimal_tour_bruteforce(matrix, "DEPOT", stops)
            rows.append({
                "stops": n,   # excludes depot
                "seed": seed,
                "nearest_neighbour": round(nn_len, 3),
                "optimal": round(opt_len, 3),
                "ratio": round(nn_len / opt_len, 4),
            })
    return rows


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def write_svg(path, rows):
    """Log-scale line chart of runtime against n, written as plain SVG."""
    width, height = 640, 400
    left, right, top, bottom = 70, 180, 30, 50
    plot_w = width - left - right
    plot_h = height - top - bottom
    series = [
        ("sort", "sort_s", "#1f77b4"),
        ("knapsack", "knapsack_s", "#ff7f0e"),
        ("graph build", "graph_build_s", "#2ca02c"),
        ("distance matrix", "distance_matrix_s", "#d62728"),
        ("nearest neighbour", "nearest_neighbour_s", "#9467bd"),
    ]
    xs = [r["n"] for r in rows]
    all_y = [max(r[k], 1e-6) for r in rows for _, k, _ in series]
    y_min, y_max = min(all_y), max(all_y)
    log_min, log_max = math.log10(y_min), math.log10(y_max) + 0.1

    def px(n):
        lo, hi = min(xs), max(xs)
        return left + (n - lo) / (hi - lo) * plot_w

    def py(v):
        return top + plot_h - (math.log10(max(v, 1e-6)) - log_min) / (log_max - log_min) * plot_h

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'font-family="sans-serif" font-size="12">',
        f'<rect width="{width}" height="{height}" fill="white"/>',
        f'<text x="{width/2}" y="18" text-anchor="middle" font-size="14">'
        f'Runtime of each step vs input size (log scale)</text>',
        f'<line x1="{left}" y1="{top+plot_h}" x2="{left+plot_w}" y2="{top+plot_h}" stroke="black"/>',
        f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top+plot_h}" stroke="black"/>',
    ]
    for n in xs:
        parts.append(f'<text x="{px(n)}" y="{top+plot_h+18}" text-anchor="middle">{n}</text>')
    parts.append(f'<text x="{left+plot_w/2}" y="{height-8}" text-anchor="middle">parcels / locations (n)</text>')
    exp = math.floor(log_min)
    while exp <= log_max:
        if log_min <= exp <= log_max:
            y = py(10 ** exp)
            parts.append(f'<line x1="{left-4}" y1="{y}" x2="{left}" y2="{y}" stroke="black"/>')
            parts.append(f'<text x="{left-8}" y="{y+4}" text-anchor="end">1e{exp}s</text>')
        exp += 1
    for idx, (label, key, colour) in enumerate(series):
        pts = " ".join(f"{px(r['n']):.1f},{py(max(r[key], 1e-6)):.1f}" for r in rows)
        parts.append(f'<polyline points="{pts}" fill="none" stroke="{colour}" stroke-width="2"/>')
        ly = top + 20 * idx + 10
        lx = left + plot_w + 15
        parts.append(f'<line x1="{lx}" y1="{ly}" x2="{lx+18}" y2="{ly}" stroke="{colour}" stroke-width="2"/>')
        parts.append(f'<text x="{lx+24}" y="{ly+4}">{label}</text>')
    parts.append("</svg>")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(parts))


def main():
    os.makedirs(OUT, exist_ok=True)
    print("Runtime benchmark (best of %d runs):" % REPEATS)
    runtime_rows = runtime_benchmark()
    write_csv(os.path.join(OUT, "benchmark.csv"), runtime_rows)
    write_svg(os.path.join(OUT, "runtime.svg"), runtime_rows)

    print("\nRoute quality benchmark (nearest neighbour vs optimum):")
    quality_rows = quality_benchmark()
    write_csv(os.path.join(OUT, "quality.csv"), quality_rows)
    by_size = {}
    for r in quality_rows:
        by_size.setdefault(r["stops"], []).append(r["ratio"])
    for n in sorted(by_size):
        ratios = by_size[n]
        print(f"  stops={n}  mean ratio={sum(ratios)/len(ratios):.4f}  "
              f"worst={max(ratios):.4f}")
    print(f"\nFiles written to {OUT}")


if __name__ == "__main__":
    main()
