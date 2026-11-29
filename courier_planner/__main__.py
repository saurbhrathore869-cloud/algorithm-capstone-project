"""Command-line entry point.

Usage:
    python -m courier_planner sample_data/sample.json
    python -m courier_planner sample_data/sample.json --json results/plan.json
"""

import argparse
import json
import sys

from .models import InputError
from .planner import plan
from .report import format_report


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Courier route and packing planner")
    parser.add_argument("problem", help="path to a JSON problem file")
    parser.add_argument("--json", dest="json_out", help="also write the raw result as JSON")
    args = parser.parse_args(argv)

    try:
        with open(args.problem, encoding="utf-8") as fh:
            data = json.load(fh)
        result = plan(data)
    except (OSError, json.JSONDecodeError, InputError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 1

    print(format_report(result))
    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=2)
        print(f"Raw result written to {args.json_out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
