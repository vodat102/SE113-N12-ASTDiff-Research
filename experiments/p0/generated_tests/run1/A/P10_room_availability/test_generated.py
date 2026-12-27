from target import is_available


def test_is_available_exceeds_supply():
    supply_value = 1
    bookings_list = [(1, 3)]
    req_start_night = 1
    req_end_night = 3
    expected_availability = False

    actual_availability = is_available(
        supply_value, bookings_list, req_start_night, req_end_night
    )

    assert (
        actual_availability == expected_availability
    ), "Expected availability to be False when demand plus new request exceeds supply"


def test_is_available_exact_boundary_supply():
    supply_value = 1
    bookings_list = [(1, 3)]
    req_start_night = 3
    req_end_night = 5
    expected_availability = True

    actual_availability = is_available(
        supply_value, bookings_list, req_start_night, req_end_night
    )

    assert (
        actual_availability == expected_availability
    ), "Expected availability to be True when request touches existing booking end without overlap"


def test_is_available_stable_within_supply():
    supply_value = 2
    bookings_list = [(1, 3)]
    req_start_night = 2
    req_end_night = 4
    expected_availability = True

    actual_availability = is_available(
        supply_value, bookings_list, req_start_night, req_end_night
    )

    assert (
        actual_availability == expected_availability
    ), "Expected availability to be True when overlapping demand remains within total supply"
