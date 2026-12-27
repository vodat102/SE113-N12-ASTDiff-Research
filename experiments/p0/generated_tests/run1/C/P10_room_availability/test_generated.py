from target import is_available


def test_is_available_exceeds_supply_on_single_night():
    supply_val = 1
    bookings_val = [(0, 10)]
    req_start_val = 0
    req_end_val = 5
    expected_available = False

    result = is_available(supply_val, bookings_val, req_start_val, req_end_val)

    assert result is expected_available, "Should return False when demand exceeds supply on any night within the requested range."


def test_is_available_boundary_end_night_exclusive():
    supply_val = 1
    bookings_val = [(0, 5)]
    req_start_val = 5
    req_end_val = 10
    expected_available = True

    result = is_available(supply_val, bookings_val, req_start_val, req_end_val)

    assert result is expected_available, "Should return True when booking ends exactly at request start, as intervals are half-open."


def test_is_available_stable_case_within_supply():
    supply_val = 2
    bookings_val = [(0, 10)]
    req_start_val = 2
    req_end_val = 8
    expected_available = True

    result = is_available(supply_val, bookings_val, req_start_val, req_end_val)

    assert result is expected_available, "Should return True when total demand plus new request does not exceed supply on any night."
