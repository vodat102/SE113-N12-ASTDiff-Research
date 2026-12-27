from target import is_available

def test_is_available_exact_supply_boundary():
    supply_limit = 1
    existing_bookings = [(0, 5)]
    request_start = 2
    request_end = 3
    expected_result = False
    
    actual_result = is_available(supply_limit, existing_bookings, request_start, request_end)
    
    assert actual_result == expected_result, f"Expected {expected_result} when request overlaps with existing bookings exceeding supply at a specific night, but got {actual_result}."

def test_is_available_stable_case_within_supply():
    supply_limit = 2
    existing_bookings = [(0, 5)]
    request_start = 2
    request_end = 3
    expected_result = True
    
    actual_result = is_available(supply_limit, existing_bookings, request_start, request_end)
    
    assert actual_result == expected_result, f"Expected {expected_result} when supply is sufficient for overlapping bookings, but got {actual_result}."

def test_is_available_non_overlapping_request():
    supply_limit = 1
    existing_bookings = [(0, 2)]
    request_start = 2
    request_end = 4
    expected_result = True
    
    actual_result = is_available(supply_limit, existing_bookings, request_start, request_end)
    
    assert actual_result == expected_result, f"Expected {expected_result} when the requested range does not overlap with any bookings, but got {actual_result}."
