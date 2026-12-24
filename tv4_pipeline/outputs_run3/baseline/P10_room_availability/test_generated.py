from target import is_available
import pytest


def test_is_available_basic_success():
    # Supply of 2 units. Booking from 1 to 5. Request for 2 to 4.
    # Demand during [2, 3] is 1. With request (+1), total demand is 2 <= 2.
    supply = 2
    bookings = [(1, 5)]
    assert is_available(supply, bookings, 2, 4) is True


def test_is_available_basic_failure():
    # Supply of 1 unit. Booking from 1 to 5. Request for 2 to 4.
    # Demand during [2, 3] is 1. With request (+1), total demand is 2 > 1.
    supply = 1
    bookings = [(1, 5)]
    assert is_available(supply, bookings, 2, 4) is False


def test_is_available_no_bookings():
    # No bookings at all, should always be available if supply >= 1
    supply = 1
    bookings = []
    assert is_available(supply, bookings, 1, 5) is True


def test_is_available_zero_supply():
    # Zero supply means no request can ever be accommodated
    supply = 0
    bookings = []
    assert is_available(supply, bookings, 1, 2) is False


def test_is_available_zero_length_request():
    # req_start == req_end means the range of nights is empty
    supply = 1
    bookings = [(1, 5)]
    # Loop range(3, 3) is empty, should return True
    assert is_available(supply, bookings, 3, 3) is True


def test_is_available_adjacent_bookings():
    # Bookings touch endpoints but do not overlap with the requested night
    # Booking 1: [1, 3), Booking 2: [5, 8). Request: [3, 5).
    supply = 1
    bookings = [(1, 3), (5, 8)]
    assert is_available(supply, bookings, 3, 5) is True


def test_is_available_overlapping_multiple_bookings():
    # Multiple bookings overlapping part of the request range
    supply = 2
    bookings = [(1, 4), (2, 6), (3, 7)]
    # Nights:
    # 3: covered by (1,4), (2,6), (3,7) -> demand = 3
    # 4: covered by (2,6), (3,7) -> demand = 2
    # Request [3, 5) checks nights 3 and 4. Night 3 demand is 3, +1 > supply(2).
    assert is_available(supply, bookings, 3, 5) is False


def test_is_available_exact_capacity_limit():
    # Supply is 2. At night 2, demand is 1. Request adds 1 -> total 2 <= 2.
    supply = 2
    bookings = [(1, 3)]
    assert is_available(supply, bookings, 2, 3) is True


def test_is_available_exceeds_capacity_limit():
    # Supply is 1. At night 2, demand is 1. Request adds 1 -> total 2 > 1.
    supply = 1
    bookings = [(1, 3)]
    assert is_available(supply, bookings, 2, 3) is False
