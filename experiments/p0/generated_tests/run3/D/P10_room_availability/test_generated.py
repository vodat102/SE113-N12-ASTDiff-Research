from target import is_available


def test_is_available_stable_case():
    supply = 2
    bookings = [(1, 5)]
    req_start = 2
    req_end = 4
    
    expected_result = True
    actual_result = is_available(supply, bookings, req_start, req_end)
    
    assert actual_result == expected_result, f"Expected {expected_result} for stable availability, but got {actual_result}"


def test_is_available_boundary_case_exact_capacity():
    supply = 1
    bookings = [(1, 3)]
    req_start = 3
    req_end = 5
    
    expected_result = True
    actual_result = is_available(supply, bookings, req_start, req_end)
    
    assert actual_result == expected_result, f"Expected {expected_result} when request touches boundary exactly at capacity limit, but got {actual_result}"


def test_is_available_boundary_case_exceeded_capacity():
    supply = 1
    bookings = [(1, 4)]
    req_start = 2
    req_end = 3
    
    expected_result = False
    actual_result = is_available(supply, bookings, req_start, req_end)
    
    assert actual_result == expected_result, f"Expected {expected_result} when booking overlaps and exceeds supply, but got {actual_result}"
