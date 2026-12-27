from target import is_available


def test_is_available_stable_case():
    supply = 1
    bookings = []
    req_start = 1
    req_end = 3
    
    expected_availability = True
    actual_availability = is_available(supply, bookings, req_start, req_end)
    
    assert actual_availability == expected_availability, "An empty booking list should always be available for any supply and range."


def test_is_available_boundary_zero_length_request():
    supply = 0
    bookings = [(1, 3)]
    req_start = 2
    req_end = 2
    
    expected_availability = True
    actual_availability = is_available(supply, bookings, req_start, req_end)
    
    assert actual_availability == expected_availability, "A zero-length request interval should evaluate to available even with zero supply."


def test_is_available_boundary_touching_intervals():
    supply = 1
    bookings = [(1, 2)]
    req_start = 2
    req_end = 3
    
    expected_availability = True
    actual_availability = is_available(supply, bookings, req_start, req_end)
    
    assert actual_availability == expected_availability, "Bookings and requests touching at the exact same boundary point should not overlap on nights."
