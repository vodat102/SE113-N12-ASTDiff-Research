from target import is_available


def test_back_to_back_bookings_night_by_night_concurrency():
    """Discriminating test for back-to-back bookings sharing a boundary night.

    Old interval logic would count both bookings as overlapping the entire range,
    while the new night-by-night logic correctly evaluates peak concurrency per night.
    """
    supply = 1
    bookings = [(1, 3), (3, 5)]
    req_start = 1
    req_end = 5

    actual_result = is_available(supply, bookings, req_start, req_end)
    expected_result = True

    assert (
        actual_result == expected_result
    ), "Back-to-back bookings should not exceed supply on any single night."


def test_unchanged_behavior_adequate_supply():
    """Verify unchanged behavior when supply is fully adequate for intersecting bookings."""
    supply = 5
    bookings = [(1, 10), (2, 8)]
    req_start = 3
    req_end = 6

    actual_result = is_available(supply, bookings, req_start, req_end)
    expected_result = True

    assert (
        actual_result == expected_result
    ), "Should return True when supply comfortably exceeds demand across all nights."
