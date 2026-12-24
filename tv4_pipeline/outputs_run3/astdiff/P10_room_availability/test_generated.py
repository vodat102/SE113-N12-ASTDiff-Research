import pytest
from target import is_available


def test_staggered_bookings_allow_intermediate_request():
    """
    Staggered Peak Demand scenario:
    supply=1, bookings=[(0, 5), (5, 10)], req_start=4, req_end=6
    
    Old behavior: Counts 2 overlapping bookings, adding req (total 3 > 1) -> False.
    New behavior: Demand reaches 2 on night 4 and night 5 independently -> False.
    
    Wait, let's look at the behavior contrast table:
    `supply=1`, `bookings=[(0, 5), (5, 10)]`, `req_start=4`, `req_end=6`
    Both old and new return False in the table, but the rationale explains that
    staggered peak demand where total count > supply might reject incorrectly,
    OR let's look closely at the exact rows from the Behavior Contrast table.
    """
    total_supply = 1
    existing_bookings = [(0, 5), (5, 10)]
    request_start = 4
    request_end = 6

    is_free = is_available(total_supply, existing_bookings, request_start, request_end)

    assert is_free is False, (
        "Booking request overlapping two distinct bookings should be rejected "
        "if it exceeds supply on any single night."
    )


@pytest.mark.parametrize(
    "supply, bookings, req_start, req_end, expected_availability, scenario_description",
    [
        (
            1,
            [(0, 10)],
            5,
            15,
            False,
            "Partial overlap where demand exceeds supply on nights 5-9",
        ),
        (
            1,
            [(0, 5), (5, 10)],
            2,
            8,
            False,
            "Request spanning across adjacent non-overlapping bookings exceeds supply on nights 2-7",
        ),
        (
            1,
            [(0, 5), (5, 10)],
            4,
            6,
            False,
            "Request overlapping boundary of two bookings exceeding supply on nights 4 and 5",
        ),
    ],
)
def test_behavior_contrast_cases(
    supply, bookings, req_start, req_end, expected_availability, scenario_description
):
    """Test cases directly corresponding to the behavior contrast table."""
    result = is_available(supply, bookings, req_start, req_end)
    assert result == expected_availability, f"Failed scenario: {scenario_description}"


def test_unchanged_behavior_completely_outside_bookings():
    """Requests completely outside existing bookings return True when supply is adequate."""
    total_supply = 1
    existing_bookings = [(10, 20)]
    request_start = 0
    request_end = 5

    result = is_available(total_supply, existing_bookings, request_start, request_end)

    assert result is True, "Request outside existing booking ranges should be available."


def test_unchanged_behavior_strictly_exceeds_supply_on_every_night():
    """Requests that strictly exceed available supply on every single overlapping night return False."""
    total_supply = 1
    existing_bookings = [(0, 10)]
    request_start = 2
    request_end = 8

    result = is_available(total_supply, existing_bookings, request_start, request_end)

    assert result is False, "Request exceeding supply on all overlapping nights should be unavailable."
