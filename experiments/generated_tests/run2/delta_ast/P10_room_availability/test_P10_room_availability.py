import pytest
from target import is_available


def test_staggered_bookings_allow_capacity_per_night():
    """
    Behavior Contrast test:
    Staggered bookings [(0, 2), (3, 5)] with supply=1 and request [1, 4).
    Old behavior: rejected (False) because 2 bookings intersect the request range globally.
    New behavior: allowed (True) because no single night exceeds supply of 1.
    """
    total_supply = 1
    existing_bookings = [(0, 2), (3, 5)]
    request_start = 1
    request_end = 4

    is_free = is_available(total_supply, existing_bookings, request_start, request_end)

    assert is_free is True, (
        "Staggered multi-night request should be permitted if individual nights "
        "do not exceed the capacity limit."
    )


@pytest.mark.parametrize(
    "supply, bookings, req_start, req_end, expected",
    [
        (
            1,
            [(1, 4)],
            1,
            4,
            False,
        ),
        (
            2,
            [(0, 5), (0, 5)],
            1,
            3,
            True,
        ),
    ],
)
def test_unchanged_behavior_capacity_checks(supply, bookings, req_start, req_end, expected):
    """
    Regression Protection test:
    Verifies that fully overlapping requests exceeding supply are correctly rejected,
    and requests well within available supply limits continue to be approved.
    """
    result = is_available(supply, bookings, req_start, req_end)

    assert result is expected, (
        f"Availability check for supply={supply}, bookings={bookings}, "
        f"range=[{req_start}, {req_end}) failed to match expected result {expected}."
    )
