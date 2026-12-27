from target import is_available


def test_is_available_stable_case():
    supply = 2
    bookings = [(1, 5)]
    req_start = 2
    req_end = 4
    expected_result = True

    actual_result = is_available(supply, bookings, req_start, req_end)

    assert (
        actual_result == expected_result
    ), "Expected is_available to return True when supply exceeds demand across all requested nights."


def test_is_available_boundary_case_exact_capacity():
    supply = 1
    bookings = [(1, 5)]
    req_start = 2
    req_end = 4
    expected_result = False

    actual_result = is_available(supply, bookings, req_start, req_end)

    assert (
        actual_result == expected_result
    ), "Expected is_available to return False when requested booking exactly meets or exceeds total supply."


def test_is_available_no_overlap_case():
    supply = 1
    bookings = [(1, 3)]
    req_start = 3
    req_end = 5
    expected_result = True

    actual_result = is_available(supply, bookings, req_start, req_end)

    assert (
        actual_result == expected_result
    ), "Expected is_available to return True when requested nights do not overlap with existing bookings."
