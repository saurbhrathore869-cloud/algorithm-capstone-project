import json
import os
import unittest

from courier_planner.models import InputError
from courier_planner.planner import plan

HERE = os.path.dirname(__file__)
SAMPLE = os.path.join(HERE, "..", "sample_data", "sample.json")


def load_sample():
    with open(SAMPLE, encoding="utf-8") as fh:
        return json.load(fh)


class PlannerEndToEndTests(unittest.TestCase):
    def test_sample_plan_is_complete_and_feasible(self):
        data = load_sample()
        result = plan(data)
        assigned = [p["id"] for t in result["trips"] for p in t["parcels"]]
        self.assertEqual(sorted(assigned), sorted(p["id"] for p in data["parcels"]))
        self.assertEqual(len(assigned), len(set(assigned)))
        for trip in result["trips"]:
            self.assertLessEqual(trip["load_kg"], data["vehicle_capacity"])
            self.assertEqual(trip["stop_order"][0], data["depot"])
            self.assertEqual(trip["stop_order"][-1], data["depot"])
            self.assertEqual(trip["full_path"][0], data["depot"])
            self.assertEqual(trip["full_path"][-1], data["depot"])

    def test_sorted_order_is_urgency_order(self):
        result = plan(load_sample())
        # P9 and P3 both have deadline 1; P9 has the higher priority, so it comes first.
        self.assertEqual(result["sorted_parcel_ids"][:2], ["P9", "P3"])

    def test_invalid_input_is_rejected(self):
        data = load_sample()
        data["parcels"][0]["location"] = "NOWHERE"
        with self.assertRaises(InputError):
            plan(data)

    def test_missing_depot_is_rejected(self):
        data = load_sample()
        data["depot"] = "ZZZ"
        with self.assertRaises(InputError):
            plan(data)


if __name__ == "__main__":
    unittest.main()
