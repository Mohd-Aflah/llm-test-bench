"""The statistics, checked against values worked out by hand."""

from math import comb

import pytest

from bench.stats import chance_of_luck, likely_range, percentile

Z2 = 1.96**2


def test_the_range_never_leaves_zero_to_one():
    """Rounding must not push the range of 0 of 40 below 0%, or that of 5 of 5 above 100%."""
    for total in range(1, 201):
        for passed in range(total + 1):
            low, high = likely_range(passed, total)
            assert 0 <= low <= high <= 1, (passed, total)
            assert low - 1e-12 <= passed / total <= high + 1e-12, (passed, total)


@pytest.mark.parametrize("total", [1, 5, 40, 263])
def test_the_range_at_none_and_at_all_passed(total):
    """At both ends the Wilson formula has a short form: z² / (n + z²) away from the end."""
    assert likely_range(0, total) == pytest.approx((0, Z2 / (total + Z2)))
    assert likely_range(total, total) == pytest.approx((total / (total + Z2), 1))


def test_the_range_is_the_same_for_passes_and_for_failures():
    low, high = likely_range(34, 40)
    assert likely_range(6, 40) == pytest.approx((1 - high, 1 - low))
    assert (low, high) == pytest.approx((0.7093, 0.9294), abs=5e-5)


def test_more_tasks_give_a_narrower_range():
    few, many = likely_range(20, 40), likely_range(200, 400)
    assert many[1] - many[0] < few[1] - few[0]
    assert few == pytest.approx((0.3520, 0.6480), abs=5e-5)


@pytest.mark.parametrize(("fixed", "broken"), [(11, 0), (16, 1), (3, 14), (10, 8), (7, 7), (0, 1)])
def test_the_luck_test_counts_every_split_at_least_as_uneven(fixed, broken):
    """Counted the slow way: all splits of the changed tasks that are as far from even as this one, or further."""
    changed = fixed + broken
    gap = abs(fixed - broken)
    as_uneven = sum(comb(changed, k) for k in range(changed + 1) if abs(changed - 2 * k) >= gap)
    assert chance_of_luck(fixed, broken) == pytest.approx(as_uneven / 2**changed)
    assert chance_of_luck(fixed, broken) == chance_of_luck(broken, fixed)


def test_six_changes_one_way_are_the_fewest_that_count():
    """Five changes, all in one direction, still leave a chance of luck above 5%."""
    assert chance_of_luck(5, 0) == 0.0625
    assert chance_of_luck(6, 0) == 0.03125


def test_a_more_uneven_split_is_less_likely_to_be_luck():
    chances = [chance_of_luck(20 - broken, broken) for broken in range(11)]
    assert chances == sorted(chances)
    assert chances[-1] == 1


def test_percentile_joins_neighbours_with_a_straight_line():
    times = [40.0, 10.0, 30.0, 20.0]
    assert percentile(times, 0.95) == pytest.approx(38.5)
    assert percentile(times, 0.25) == pytest.approx(17.5)
    assert (percentile(times, 0), percentile(times, 1)) == (10, 40)
    assert times == [40.0, 10.0, 30.0, 20.0]


def test_percentile_of_one_value_and_of_none():
    assert percentile([3.0], 0.95) == 3
    assert percentile([], 0.5) == 0
