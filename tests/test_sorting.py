import random
import unittest

from courier_planner.models import Parcel
from courier_planner.sorting import merge_sort, sort_parcels


class MergeSortTests(unittest.TestCase):
    def test_matches_builtin_sorted_on_random_data(self):
        rng = random.Random(1)
        for _ in range(200):
            data = [rng.randint(-50, 50) for _ in range(rng.randint(0, 40))]
            self.assertEqual(merge_sort(data, key=lambda x: x), sorted(data))

    def test_is_stable(self):
        items = [("a", 2), ("b", 1), ("c", 2), ("d", 1)]
        result = merge_sort(items, key=lambda t: t[1])
        self.assertEqual(result, [("b", 1), ("d", 1), ("a", 2), ("c", 2)])

    def test_does_not_mutate_input(self):
        data = [3, 1, 2]
        merge_sort(data, key=lambda x: x)
        self.assertEqual(data, [3, 1, 2])


class ParcelSortTests(unittest.TestCase):
    def test_earlier_deadline_first_then_higher_priority(self):
        parcels = [
            Parcel("x", 1, 5, 4, "L"),
            Parcel("y", 1, 9, 4, "L"),
            Parcel("z", 1, 1, 1, "L"),
        ]
        order = [p.id for p in sort_parcels(parcels)]
        self.assertEqual(order, ["z", "y", "x"])


if __name__ == "__main__":
    unittest.main()
