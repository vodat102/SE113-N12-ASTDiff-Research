from target import is_available


def test_is_available_zero_length_request():
    # Boundary case: zero-length request range where req_start == req_end
    assert is_available(1, [(0, 5)], 2, 2) is True


def test_is_available_stable_disjoint_bookings():
    # Stable case: bookings are completely outside the requested range
    assert is_available(1, [(0, 2)], 3, 5) is True


def test_is_available_current_night_by_night_behavior():
    # Current behavior test: checking night-by-night capacity where demand exceeds supply on night 2
    assert is_available(1, [(0, 3), (2, 5)], 1, 4) is False
