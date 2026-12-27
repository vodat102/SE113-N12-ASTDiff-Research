from target import is_available


def test_is_available_stable_case():
    supply = 2
    bookings = [(0, 5)]
    req_start = 1
    req_end = 4
    expected_result = True
    actual_result = is_available(supply, bookings, req_start, req_end)
    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"


def test_is_available_boundary_case():
    supply = 1
    bookings = [(0, 5)]
    req_start = 1
    req_end = 4
    expected_result = False
    actual_result = is_available(supply, bookings, req_start, req_end)
    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"


def test_is_available_no_overlap_case():
    supply = 1
    bookings = [(0, 2)]
    req_start = 3
    req_end = 5
    expected_result = True
    actual_result = is_available(supply, bookings, req_start, req_end)
    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"
