import pytest
from target import overlaps


@pytest.mark.parametrize(
    "a_start, a_end, b_start, b_end",
    [
        (1, 5, 5, 10),
        (1, 2, 2, 3),
    ],
)
def test_overlaps_touching_intervals_returns_false(a_start, a_end, b_start, b_end):
    """Verify that intervals touching at endpoints do not overlap under the new strict inequality rule."""
    result = overlaps(a_start, a_end, b_start, b_end)
    assert result is False, "Touching intervals should be treated as non-overlapping under strict inequality."


def test_overlaps_partial_overlap_returns_true():
    """Verify that partially overlapping intervals continue to return True."""
    first_interval_start = 1
    first_interval_end = 5
    second_interval_start = 4
    second_interval_end = 10

    result = overlaps(first_interval_start, first_interval_end, second_interval_start, second_interval_end)
    
    assert result is True, "Partially overlapping intervals must still be detected as overlapping."


def test_overlaps_disjoint_intervals_returns_false():
    """Verify that completely disjoint intervals continue to return False."""
    first_interval_start = 1
    first_interval_end = 2
    second_interval_start = 3
    second_interval_end = 4

    result = overlaps(first_interval_start, first_interval_end, second_interval_start, second_interval_end)
    
    assert result is False, "Disjoint intervals must not be detected as overlapping."
