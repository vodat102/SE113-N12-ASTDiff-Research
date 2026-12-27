from target import is_available


def test_is_available_stable_case():
    supply = 2
    bookings = [(1, 3)]
    req_start = 1
    req_end = 3
    
    expected_available = True
    actual_available = is_available(supply, bookings, req_start, req_end)
    
    assert actual_available == expected_available, "Requested range should be available when supply exceeds demand."


def test_is_available_boundary_case():
    supply = 1
    bookings = [(1, 3)]
    req_start = 1
    req_end = 3
    
    expected_available = False
    actual_available = is_available(supply, bookings, req_start, req_end)
    
    assert actual_available == expected_available, "Requested range should not be available when demand plus one equals supply limit."


def test_is_available_no_overlap_case():
    supply = 1
    bookings = [(1, 3)]
    req_start = 3
    req_end = 5
    
    expected_available = True
    actual_available = is_available(supply, bookings, req_start, req_end)
    
    assert actual_available == expected_available, "Requested range should be available when bookings do not overlap with the request."
