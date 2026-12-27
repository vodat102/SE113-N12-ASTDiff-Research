from target import is_available


def test_is_available_zero_length_request():
    # Boundary case: zero-length request (req_start == req_end)
    # The range is empty, so the function should immediately return True.
    assert is_available(1, [(0, 5)], 2, 2) is True


def test_is_available_exact_boundary_touching():
    # Stable/Boundary case: exact boundary touching
    # Booking ends at 2, and request starts at 2. Half-open intervals mean no overlap on night 2.
    assert is_available(1, [(1, 2)], 2, 3) is True


def test_is_available_exceeds_supply_night_by_night():
    # Stable case: night-by-night demand evaluation across multiple bookings
    # Request [1, 3) checks night 1 (covered by [0, 2)) and night 2 (covered by [2, 4)).
    # Max demand on each night is 1, adding 1 exceeds supply of 1.
    assert is_available(1, [(0, 2), (2, 4)], 1, 3) is False
