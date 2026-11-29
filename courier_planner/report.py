"""Human-readable formatting of planner results."""


def format_report(result: dict) -> str:
    lines = []
    lines.append("=" * 64)
    lines.append("COURIER PLAN")
    lines.append("=" * 64)
    lines.append(f"Depot: {result['depot']}")
    lines.append(f"Parcels in urgency order: {', '.join(result['sorted_parcel_ids'])}")
    lines.append(f"Customer graph edges: {result['graph_edges']}")

    if result["unassignable_parcel_ids"]:
        lines.append("Unassignable (heavier than vehicle): "
                     + ", ".join(result["unassignable_parcel_ids"]))

    for trip in result["trips"]:
        lines.append("")
        lines.append(f"--- Trip {trip['trip']} ---")
        lines.append("Packing plan:")
        for p in trip["parcels"]:
            lines.append(
                f"  {p['id']:<6} {p['weight']:>3} kg  priority {p['priority']:>3}  "
                f"deadline {p['deadline']:>3} h  -> {p['location']}"
            )
        lines.append(
            f"  Load {trip['load_kg']} / {trip['capacity_kg']} kg, "
            f"priority total {trip['priority_total']}"
        )
        lines.append("Delivery route (stop order): " + " -> ".join(trip["stop_order"]))
        lines.append(f"Route length: {trip['route_length']}")
        lines.append("Full path: " + " -> ".join(trip["full_path"]))

    lines.append("")
    return "\n".join(lines)
