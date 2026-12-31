"""Deciding whether a difference is real. Copyright (c) 2026 Mohammed Aflah. MIT Licence."""

from math import comb, sqrt


def likely_range(passed: int, total: int, z: float = 1.96) -> tuple[float, float]:
    """95% range for a pass rate, by the Wilson method. Works for small tests, unlike the usual formula."""
    if total == 0:
        return 0.0, 1.0
    p = passed / total
    scale = 1 + z * z / total
    middle = p + z * z / (2 * total)
    spread = z * sqrt(p * (1 - p) / total + z * z / (4 * total * total))
    # Rounding could otherwise leave the ends a hair outside 0 to 1, and 0 of 40 would print as -0%.
    return max(0.0, (middle - spread) / scale), min(1.0, (middle + spread) / scale)


def chance_of_luck(fixed: int, broken: int) -> float:
    """McNemar's exact test: how often luck alone would give a split at least this uneven.

    Both versions answer the same cases, so only the cases where they differ say anything.
    """
    changed = fixed + broken
    if changed == 0:
        return 1.0
    tail = sum(comb(changed, k) for k in range(min(fixed, broken) + 1)) / 2**changed
    return min(1.0, 2 * tail)


def percentile(values: list[float], share: float) -> float:
    """The value below which this share of the list falls, joining neighbours with a straight line."""
    if not values:
        return 0.0
    ordered = sorted(values)
    place = (len(ordered) - 1) * share
    low = int(place)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (place - low)
