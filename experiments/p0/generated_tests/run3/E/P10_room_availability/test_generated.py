from target import is_available


def test_is_available_zero_length_request_boundary():
    supply = 1
    bookings = [(1, 3)]
    req_start = 3
    req_end = 3
    
    expected_availability = True
    actual_availability = is_available(supply, bookings, req_start, req_end)
    
    assert actual_availability == expected_availability, "Zero-length request range should trivially be available"


def test_is_available_exact_capacity_conflict():
    supply = 1
    bookings = [(1, 4)]
    req_start = 2
    req_end = 3
    
    expected_availability = False
    actual_availability = is_available(supply, bookings, req_start, req_end)
    
    assert actual_availability == expected_availability, "Request overlapping an existing booking exceeding supply should be unavailable"


def test_is_available_granular_non_overlapping_nights_stable():
    supply = 1
    bookings = [(1, 3), (3, 5)]
    req_start = 2
    req_end = 4
    
    expected_availability = True
    actual_availability = is_available(supply, bookings, req_start, req_end)
    
    assert actual_availability == expected_availability, "Adjacent bookings on different individual nights should not simultaneously exceed supply"
