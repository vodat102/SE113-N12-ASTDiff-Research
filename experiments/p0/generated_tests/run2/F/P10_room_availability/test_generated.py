from target import is_available

def test_is_available_zero_length_request():
    supply_limit = 1
    bookings = [(1, 5)]
    req_start = 3
    req_end = 3
    expected_available = True
    
    result = is_available(supply_limit, bookings, req_start, req_end)
    
    assert result == expected_available, f"Expected zero-length request interval to be available, got {result}"

def test_is_available_exceeds_supply_on_night():
    supply_limit = 1
    bookings = [(1, 4)]
    req_start = 2
    req_end = 3
    expected_available = False
    
    result = is_available(supply_limit, bookings, req_start, req_end)
    
    assert result == expected_available, f"Expected request overlapping an existing booking at capacity to be unavailable, got {result}"

def test_is_available_stable_disjoint_booking():
    supply_limit = 1
    bookings = [(0, 2)]
    req_start = 2
    req_end = 4
    expected_available = True
    
    result = is_available(supply_limit, bookings, req_start, req_end)
    
    assert result == expected_available, f"Expected request with fully disjoint bookings to be available, got {result}"
