"""Data models and input validation."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Parcel:
    id: str
    weight: int      # kilograms, positive integer
    priority: int    # business importance, positive integer (higher = more important)
    deadline: int    # hours from now, smaller = more urgent
    location: str    # id of the delivery point


@dataclass(frozen=True)
class Location:
    id: str
    x: float
    y: float


class InputError(ValueError):
    """Raised when the input problem description is malformed."""


def load_problem(data: dict):
    """Validate a raw dict (parsed JSON) and return (depot_id, locations, parcels, capacity, k)."""
    try:
        depot = data["depot"]
        capacity = int(data["vehicle_capacity"])
        k = int(data.get("k", 6))
        raw_locations = data["locations"]
        raw_parcels = data["parcels"]
    except KeyError as missing:
        raise InputError(f"missing required field: {missing}") from None

    if capacity <= 0:
        raise InputError("vehicle_capacity must be positive")
    if k < 1:
        raise InputError("k must be at least 1")

    locations = {}
    for item in raw_locations:
        loc = Location(str(item["id"]), float(item["x"]), float(item["y"]))
        if loc.id in locations:
            raise InputError(f"duplicate location id: {loc.id}")
        locations[loc.id] = loc
    if depot not in locations:
        raise InputError(f"depot '{depot}' is not in the locations list")

    parcels = []
    seen = set()
    for item in raw_parcels:
        p = Parcel(
            id=str(item["id"]),
            weight=int(item["weight"]),
            priority=int(item["priority"]),
            deadline=int(item["deadline"]),
            location=str(item["location"]),
        )
        if p.id in seen:
            raise InputError(f"duplicate parcel id: {p.id}")
        seen.add(p.id)
        if p.weight <= 0 or p.priority <= 0:
            raise InputError(f"parcel {p.id}: weight and priority must be positive")
        if p.location not in locations:
            raise InputError(f"parcel {p.id}: unknown location '{p.location}'")
        parcels.append(p)

    return depot, locations, parcels, capacity, k
