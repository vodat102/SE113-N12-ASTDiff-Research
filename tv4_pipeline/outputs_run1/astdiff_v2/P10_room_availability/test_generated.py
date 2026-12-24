from target import is_available


def test_is_available_peak_demand_within_supply_across_disjoint_nights():
    """
    Discriminates NEW behavior from OLD behavior.
    Existing bookings overlap with parts of the requested range, but on completely
    disjoint subsets of nights, so peak concurrent demand never exceeds supply.
    OLD behavior (global interval overlap) would return False.
    NEW behavior (per-night capacity check) should return True.
    """
    supply = 1
    # Existing booking covers nights 0 to 5
    # Another booking covers nights 5 to 10
    bookings = [
        {"start": 0, "end": 5},
        {"start": 5, "end": 10},
    ]
    req_start = 2
    req_end = 8

    actual_availability = is_available(supply, bookings, req_start, req_end)

    expected_availability = True
    assert actual_availability == expected_availability, (
        f"Expected {expected_availability} because bookings are disjoint per night, "
        f"but got {actual_availability}."
    )


def test_is_available_single_night_exceeds_capacity():
    """
    Discriminates NEW behavior from OLD behavior.
    Over the whole range, total overlapping bookings count is low, but a single
    night within the range exceeds capacity.
    OLD behavior would allow it if total concurrent count across the interval looked fine.
    NEW behavior must detect the peak conflict on that individual night and return False.
    """
    supply = 1
    bookings = [
        {"start": 3, "end": 4},
    ]
    req_start = 2
    req_end = 6

    actual_availability = is_available(supply, bookings, req_start, req_end)

    expected_availability = False
    assert actual_availability == expected_availability, (
        f"Expected {expected_availability} because night 3 exceeds capacity, "
        f"but got {actual_availability}."
    )


def test_is_available_empty_requested_range():
    """
    Verifies unchanged behavior.
    An empty requested range (req_start == req_end) should correctly return True
    without checking or failing on any bookings.
    """
    supply = 1
    bookings = [
        {"start": 0, "end": 5},
    ]
    req_start = 3
    req_end = 3

    actual_availability = is_available(supply, bookings, req_start, req_end)

    expected_availability = True
    assert actual_availability == expected_availability, (
        f"Expected {expected_availability} for an empty date range, "
        f"but got {actual_availability}."
    )
