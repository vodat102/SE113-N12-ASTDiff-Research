from target import is_available


def test_is_available_zero_length_request():
    supply_limit = 1
    existing_bookings = [(0, 5)]
    request_start = 2
    request_end = 2
    
    result = is_available(supply_limit, existing_bookings, request_start, request_end)
    
    expected_availability = True
    assert result == expected_availability, f"Expected zero-length request to be available, but got {result}"


def test_is_available_back_to_back_touching_boundary():
    supply_limit = 1
    existing_bookings = [(1, 2)]
    request_start = 2
    request_end = 3
    
    result = is_available(supply_limit, existing_bookings, request_start, request_end)
    
    expected_availability = True
    assert result == expected_availability, f"Expected back-to-back touching interval to be available, but got {result}"


def test_is_available_exceeds_supply_across_nights():
    supply_limit = 1
    existing_bookings = [(0, 2), (2, 4)]
    request_start = 1
    request_end = 3
    
    result = is_available(supply_limit, existing_bookings, request_start, request_end)
    
    expected_availability = False
    assert result == expected_availability, f"Expected request to exceed supply and be unavailable, but got {result}"
