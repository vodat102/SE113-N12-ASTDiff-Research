import pytest
from target import is_available


def test_staggered_partial_overlap_allows_booking():
    """Validates contrast row 1:
    OLD behavior rejected because of interval overlap.
    NEW behavior allows because the booking ends at night 4, leaving nights 5 and 6 free.
    """
    total_room_supply = 1
    existing_bookings = [(0, 5)]
    request_start = 2
    request_end = 7

    is_room_available = is_available(
        total_room_supply, existing_bookings, request_start, request_end
    )

    assert is_room_available is True, (
        "Should return True because the requested range [2, 7) only partially overlaps "
        "with booking [0, 5), leaving nights 5 and 6 completely free."
    )


def test_staggered_sequential_bookings_within_supply():
    """Validates contrast row 2:
    OLD behavior rejected range [1, 3) because both bookings intersected it.
    NEW behavior allows because bookings are sequential (night 1 and night 2 individually),
    never exceeding a supply of 1 on any single night.
    """
    total_room_supply = 1
    existing_bookings = [(0, 2), (2, 4)]
    request_start = 1
    request_end = 3

    is_room_available = is_available(
        total_room_supply, existing_bookings, request_start, request_end
    )

    assert is_room_available is True, (
        "Should return True because peak demand across individual nights never "
        "exceeds supply of 1."
    )


def test_unchanged_empty_range_request():
    """Verifies unchanged behavior:
    Requests where req_start == req_end return True because the range is empty.
    """
    total_room_supply = 1
    existing_bookings = [(0, 5)]
    request_start = 3
    request_end = 3

    is_room_available = is_available(
        total_room_supply, existing_bookings, request_start, request_end
    )

    assert is_room_available is True, (
        "Should return True for an empty requested range regardless of existing bookings."
    )


def test_unchanged_fully_exceeds_supply_limit():
    """Verifies unchanged behavior:
    Requests that completely exceed the supply limit on every night return False.
    """
    total_room_supply = 1
    existing_bookings = [(1, 4)]
    request_start = 2
    request_end = 3

    is_room_available = is_available(
        total_room_supply, existing_bookings, request_start, request_end
    )

    assert is_room_available is False, (
        "Should return False because supply is exhausted by existing bookings on the requested night."
    )
