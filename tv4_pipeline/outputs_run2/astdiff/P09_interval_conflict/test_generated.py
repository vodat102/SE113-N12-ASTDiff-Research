import pytest
from target import overlaps


@pytest.mark.parametrize(
    "a_start, a_end, b_start, b_end",
    [
        (1, 5, 5, 10),
        (5, 10, 1, 5),
    ],
)
def test_overlaps_endpoint_touching_returns_false(a_start, a_end, b_start, b_end):
    """Verify that intervals touching exactly at the boundary do not overlap (exclusive boundary)."""
    result = overlaps(a_start, a_end, b_start, b_end)
    assert result is False, "Back-to-back bookings where one ends as another starts should not conflict"


@pytest.mark.parametrize(
    "a_start, a_end, b_start, b_end",
    [
        (1, 5, 4, 10),
        (4, 10, 1, 5),
    ],
)
def test_overlaps_partial_overlap_remains_true(a_start, a_end, b_start, b_end):
    """Verify that intervals with a partial overlap continue to be flagged as conflicts."""
    result = overlaps(a_start, a_end, b_start, b_end)
    assert result is True, "Intervals sharing positive duration of time must still register as overlaps"


@pytest.mark.parametrize(
    "a_start, a_end, b_start, b_end",
    [
        (1, 5, 3, 7),
        (1, 5, 2, 4),
    ],
)
def test_overlaps_unchanged_positive_duration_overlap(a_start, a_end, b_start, b_end):
    """Verify unchanged behavior for intersecting intervals with positive duration."""
    result = overlaps(a_start, a_end, b_start, b_end)
    assert result is True, "Intersecting intervals must continue to return True"


@pytest.mark.parametrize(
    "a_start, a_end, b_start, b_end",
    [
        (1, 2, 3, 4),
        (5, 6, 1, 2),
    ],
)
def test_overlaps_unchanged_disjoint_intervals(a_start, a_end, b_start, b_end):
    """Verify unchanged behavior for completely disjoint intervals."""
    result = overlaps(a_start, a_end, b_start, b_end)
    assert result is False, "Completely disjoint intervals must continue to return False"
