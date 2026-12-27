from target import is_available


def test_is_available_stable_case():
    supply = 2
    bookings = [(0, 5)]
    req_start = 1
    req_end = 4
    expected_result = True
    actual_result = is_available(supply, bookings, req_start, req_end)
    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"


def test_is_available_boundary_case_exceeds_supply():
    supply = 1
    bookings = [(1, 4)]
    req_start = 2
    req_end = 3
    expected_result = False
    actual_result = is_available(supply, bookings, req_start, req_end)
    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"


def test_is_available_boundary_case_exact_supply():
    supply = 1
    bookings = [(1, 4)]
    req_start = 4
    req_end = 5
    expected_result = True
    actual_result = is_available(supply, bookings, req_start, req_end)
    assert actual_result == expected_result, f"Expected {expected_result}, but got {actual_result}"
