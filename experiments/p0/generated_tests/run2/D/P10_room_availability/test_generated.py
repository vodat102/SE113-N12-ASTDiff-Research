from target import is_available

def test_is_available_boundary_exact_supply():
    supply_limit = 1
    existing_bookings = [(1, 5)]
    request_start = 3
    request_end = 7
    expected_result = False
    
    actual_result = is_available(supply_limit, existing_bookings, request_start, request_end)
    
    assert actual_result == expected_result, "Should return False when overlapping demand equals supply plus one at the boundary night."

def test_is_available_stable_sufficient_supply():
    supply_limit = 2
    existing_bookings = [(1, 5)]
    request_start = 3
    request_end = 7
    expected_result = True
    
    actual_result = is_available(supply_limit, existing_bookings, request_start, request_end)
    
    assert actual_result == expected_result, "Should return True when supply is sufficient to cover demand across all requested nights."

def test_is_available_stable_no_bookings():
    supply_limit = 1
    existing_bookings = []
    request_start = 0
    request_end = 3
    expected_result = True
    
    actual_result = is_available(supply_limit, existing_bookings, request_start, request_end)
    
    assert actual_result == expected_result, "Should return True when there are no existing bookings."
