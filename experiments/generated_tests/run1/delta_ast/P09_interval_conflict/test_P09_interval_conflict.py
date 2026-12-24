import pytest
from target import overlaps


@pytest.mark.parametrize(
    "a_start, a_end, b_start, b_end, expected_result",
    [
        (1, 5, 5, 10, False),
        (5, 10, 1, 5, False),
    ],
)
def test_overlaps_touching_intervals_strict_inequality(a_start, a_end, b_start, b_end, expected_result):
    """Verify that touching intervals (where one ends as the other starts) do not overlap under the new strict rule."""
    is_overlapping = overlaps(a_start, a_end, b_start, b_end)
    assert is_overlapping == expected_result, (
        f"Expected touching intervals ({a_start}, {a_end}) and ({b_start}, {b_end}) "
        f"to yield {expected_result}, but got {is_overlapping}"
    )


def test_overlaps_proper_overlap_unchanged():
    """Verify that intervals with a proper overlap continue to return True."""
    first_booking_start = 1
    first_booking_end = 5
    second_booking_start = 4
    second_booking_end = 10

    is_overlapping = overlaps(first_booking_start, first_booking_end, second_booking_start, second_booking_end)
    assert is_overlapping is True, "Expected properly overlapping intervals to return True"


def test_overlaps_entirely_disjoint_unchanged():
    """Verify that intervals with a clear gap between them continue to return False."""
    first_booking_start = 1
    first_booking_end = 3
    second_booking_start = 4
    second_booking_end = 6

    is_overlapping = overlaps(first_booking_start, first_booking_end, second_booking_start, second_booking_end)
    assert is_overlapping is False, "Expected entirely disjoint intervals with a gap to return False"
