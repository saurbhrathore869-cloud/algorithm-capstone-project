"""Phase 2a - parcel sorting.

Merge sort is used because it runs in O(n log n) time in the best, average
and worst case and is stable (parcels with equal urgency keep their input
order). Quicksort would be faster in practice on random data but degrades to
O(n^2) on adversarial input, which matters for a planning system.
"""

from typing import Callable, List, TypeVar

T = TypeVar("T")


def merge_sort(items: List[T], key: Callable[[T], object]) -> List[T]:
    """Return a new list sorted by key using top-down merge sort."""
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)

    merged: List[T] = []
    i = j = 0
    while i < len(left) and j < len(right):
        # Strict "<" keeps the sort stable: ties take the left element first.
        if key(right[j]) < key(left[i]):
            merged.append(right[j])
            j += 1
        else:
            merged.append(left[i])
            i += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def urgency_key(parcel):
    """Earlier deadline first; among equal deadlines, higher priority first."""
    return (parcel.deadline, -parcel.priority, parcel.id)


def sort_parcels(parcels):
    return merge_sort(parcels, urgency_key)
