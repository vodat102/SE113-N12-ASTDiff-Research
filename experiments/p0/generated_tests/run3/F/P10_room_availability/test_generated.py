from target import is_available


def test_is_available_zero_length_request_boundary():
    supply = 1
    bookings = [(1, 3)]
    req_start = 3
    req_end = 3

    actual = is_available(supply, bookings, req_start, req_end)
    expected = True

    assert actual == expected, f"Expected {expected} for zero-length request range, but got {actual}"


def test_is_available_touching_boundaries_stable():
    supply = 1
    bookings = [(1, 3)]
    req_start = 3
    req_end = 5

    actual = is_available(supply, bookings, req_start, req_end)
    expected = True

    assert actual == expected, f"Expected {expected} when request starts where booking ends, but got {actual}"


def test_is_available_granular_night_overlap_stable():
    supply = 1
    bookings = [(1, 3), (3, 5)]
    req_start = 2
    req_end = 4

    actual = is_available(supply, bookings, req_start, req_end)
    expected = True

    assert actual == expected, f"Expected {expected} when demand is distributed across non-overlapping nights, but got {actual}"
