from target import is_available


def test_is_available_zero_length_request():
    # Boundary case: Zero-length request range where req_start == req_end
    # The range is empty, so it should return True immediately.
    assert is_available(supply=1, bookings=[(1, 4)], req_start=2, req_end=2) is True


def test_is_available_touching_boundaries():
    # Stable case / Boundary case: Booking ends exactly where request starts
    # Half-open intervals mean [1, 3) and [3, 5) do not conflict at night 3.
    assert is_available(supply=1, bookings=[(1, 3)], req_start=3, req_end=5) is True


def test_is_available_granularity_per_night():
    # Stable case: Multiple bookings overlap parts of the request range,
    # but no single night exceeds supply (granular per-night check).
    assert is_available(supply=1, bookings=[(1, 3), (3, 5)], req_start=2, req_end=4) is True
