from target import is_available


def test_is_available_stable_case():
    supply = 2
    bookings = [(1, 3)]
    req_start = 5
    req_end = 7
    expected_result = True

    actual_result = is_available(supply, bookings, req_start, req_end)

    assert (
        actual_result == expected_result
    ), f"Expected {expected_result} when supply is sufficient and booking does not overlap, but got {actual_result}"


def test_is_available_boundary_exact_capacity():
    supply = 1
    bookings = [(1, 3)]
    req_start = 3
    req_end = 5
    expected_result = True

    actual_result = is_available(supply, bookings, req_start, req_end)

    assert (
        actual_result == expected_result
    ), f"Expected {expected_result} when demand exactly equals supply, but got {actual_result}"


def test_is_available_exceeds_capacity():
    supply = 1
    bookings = [(1, 3)]
    req_start = 2
    req_end = 4
    expected_result = False

    actual_result = is_available(supply, bookings, req_start, req_end)

    assert (
        actual_result == expected_result
    ), f"Expected {expected_result} when demand plus new request exceeds supply, but got {actual_result}"
