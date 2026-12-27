from target import is_available


def test_is_available_stable():
    supply = 2
    bookings = [(1, 5)]
    req_start = 5
    req_end = 8
    expected = True
    actual = is_available(supply, bookings, req_start, req_end)
    assert actual == expected, "Should be available when bookings do not overlap with the requested range"


def test_is_available_boundary():
    supply = 1
    bookings = [(1, 5)]
    req_start = 3
    req_end = 6
    expected = False
    actual = is_available(supply, bookings, req_start, req_end)
    assert actual == expected, "Should not be available when demand meets supply on overlapping nights"


def test_is_available_exact_touch():
    supply = 1
    bookings = [(1, 5)]
    req_start = 5
    req_end = 8
    expected = True
    actual = is_available(supply, bookings, req_start, req_end)
    assert actual == expected, "Should be available when booking ends exactly where request starts"
