from target import is_available

def test_is_available_exact_capacity_boundary():
    supply_limit = 1
    existing_bookings = []
    request_start = 0
    request_end = 5
    expected_result = True
    
    actual_result = is_available(supply_limit, existing_bookings, request_start, request_end)
    
    assert actual_result is expected_result, "Should allow booking when demand plus requested unit equals supply exactly across all nights"

def test_is_available_exceeds_capacity_boundary():
    supply_limit = 1
    existing_bookings = [(0, 5)]
    request_start = 2
    request_end = 3
    expected_result = False
    
    actual_result = is_available(supply_limit, existing_bookings, request_start, request_end)
    
    assert actual_result is expected_result, "Should reject booking when demand plus requested unit exceeds supply on any single night"

def test_is_available_stable_case():
    supply_limit = 2
    existing_bookings = [(0, 3)]
    request_start = 5
    request_end = 8
    expected_result = True
    
    actual_result = is_available(supply_limit, existing_bookings, request_start, request_end)
    
    assert actual_result is expected_result, "Should allow booking when requested range does not overlap with existing bookings and supply is sufficient"
