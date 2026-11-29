import itertools
import random
import unittest

from courier_planner.models import Parcel
from courier_planner.packing import knapsack, plan_packing


def brute_force_best(parcels, capacity):
    best = 0
    for mask in range(1 << len(parcels)):
        weight = value = 0
        for i, p in enumerate(parcels):
            if mask >> i & 1:
                weight += p.weight
                value += p.priority
        if weight <= capacity:
            best = max(best, value)
    return best


def random_parcels(rng, n):
    return [
        Parcel(f"p{i}", rng.randint(1, 15), rng.randint(1, 20), i, "L")
        for i in range(n)
    ]


class KnapsackTests(unittest.TestCase):
    def test_known_small_instance(self):
        parcels = [
            Parcel("a", 2, 3, 0, "L"),
            Parcel("b", 3, 4, 0, "L"),
            Parcel("c", 4, 5, 0, "L"),
            Parcel("d", 5, 6, 0, "L"),
        ]
        chosen, value, _ = knapsack(parcels, 5)
        self.assertEqual(value, 7)                       # a + b
        self.assertEqual({p.id for p in chosen}, {"a", "b"})

    def test_chosen_set_respects_capacity_and_value(self):
        rng = random.Random(7)
        for _ in range(100):
            parcels = random_parcels(rng, rng.randint(0, 8))
            capacity = rng.randint(1, 30)
            chosen, value, _ = knapsack(parcels, capacity)
            self.assertLessEqual(sum(p.weight for p in chosen), capacity)
            self.assertEqual(sum(p.priority for p in chosen), value)

    def test_matches_brute_force(self):
        rng = random.Random(11)
        for _ in range(150):
            parcels = random_parcels(rng, rng.randint(0, 9))
            capacity = rng.randint(1, 40)
            _, value, _ = knapsack(parcels, capacity)
            self.assertEqual(value, brute_force_best(parcels, capacity))


class PlanPackingTests(unittest.TestCase):
    def test_every_parcel_assigned_once_and_trips_fit(self):
        rng = random.Random(3)
        parcels = random_parcels(rng, 25)
        capacity = 30
        trips, unassignable = plan_packing(parcels, capacity)
        self.assertEqual(unassignable, [])
        ids = [p.id for trip in trips for p in trip]
        self.assertEqual(sorted(ids), sorted(p.id for p in parcels))
        for trip in trips:
            self.assertLessEqual(sum(p.weight for p in trip), capacity)

    def test_oversized_parcel_is_reported(self):
        parcels = [Parcel("big", 99, 1, 0, "L"), Parcel("ok", 2, 1, 0, "L")]
        trips, unassignable = plan_packing(parcels, 10)
        self.assertEqual([p.id for p in unassignable], ["big"])
        self.assertEqual([p.id for t in trips for p in t], ["ok"])


if __name__ == "__main__":
    unittest.main()
