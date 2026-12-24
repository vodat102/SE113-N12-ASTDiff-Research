from target import is_available


def test_is_available_partial_overlap_granularity():
    """Verify that a booking only partially overlapping the requested range

    does not over-allocate capacity across the entire range (New behavior).
    Old behavior would incorrectly flag this as an over-capacity conflict.
    """
    supply = 1
    bookings = [(0, 5)]
    req_start = 2
    req_end = 4

    actual_result = is_available(supply, bookings, req_start, req_end)

    expected_result = True
    assert actual_result == expected_result, "Partial overlaps should be checked night-by-night rather than failing the entire range."


def test_is_available_empty_range_unchanged():
    """Verify that an empty request range where req_start equals req_end

    immediately returns True without requiring execution.
    """
    supply = 1
    bookings = [(1, 3)]
    req_start = 2
    req_end = 2

    actual_result = is_available(supply, bookings, req_start, req_end)

    expected_result = True
    assert actual_result == expected_result, "An empty request range (start equals end) should always be available."
