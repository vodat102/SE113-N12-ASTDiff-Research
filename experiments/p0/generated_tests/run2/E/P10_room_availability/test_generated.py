from target import is_available


def test_is_available_zero_length_request():
    supply_limit = 1
    existing_bookings = [(0, 5)]
    req_start = 2
    req_end = 2
    
    expected_result = True
    actual_result = is_available(supply_limit, existing_bookings, req_start, req_end)
    
    assert actual_result == expected_result, f"Expected zero-length request to be available, got {actual_result}"


def test_is_available_stable_case_within_capacity():
    supply_limit = 2
    existing_bookings = [(0, 5)]
    req_start = 1
    req_end = 4
    
    expected_result = True
    actual_result = is_available(supply_limit, existing_bookings, req_start, req_end)
    
    assert actual_result == expected_result, f"Expected request to be available within supply limit, got {actual_result}"


def test_is_available_exceeds_capacity():
    supply_limit = 1
    existing_bookings = [(0, 5)]
    req_start = 1
    req_end = 4
    
    expected_result = False
    actual_result = is_available(supply_limit, existing_bookings, req_start, req_end)
    
    assert actual_result == expected_result, f"Expected request to exceed supply limit, got {actual_result}"
