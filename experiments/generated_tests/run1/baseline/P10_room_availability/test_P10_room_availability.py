from target import is_available
import pytest


def test_is_available_basic_success():
    # Supply of 2 units. No bookings. Any range should be available.
    assert is_available(supply=2, bookings=[], req_start=1, req_end=5) is True


def test_is_available_single_night_success():
    # Supply 1, booking doesn't overlap the requested night.
    bookings = [(1, 3)]
    # Requesting night 3 to 4 (night 3 is exclusive end for booking, so [3, 4) is free)
    assert is_available(supply=1, bookings=bookings, req_start=3, req_end=4) is True


def test_is_available_single_night_failure():
    # Supply 1, booking covers night 2 ([1, 3)). Requesting night 2 ([2, 3)).
    bookings = [(1, 3)]
    assert is_available(supply=1, bookings=bookings, req_start=2, req_end=3) is False


def test_is_available_exact_capacity_reached():
    # Supply 2. Existing booking on [2, 5) uses 1 unit.
    # Requesting [2, 4) requires +1 unit (total demand 2), which matches supply 2.
    bookings = [(2, 5)]
    assert is_available(supply=2, bookings=bookings, req_start=2, req_end=4) is True


def test_is_available_capacity_exceeded():
    # Supply 1. Existing booking on [2, 5) uses 1 unit.
    # Requesting [2, 4) requires +1 unit (total demand 2), which exceeds supply 1.
    bookings = [(2, 5)]
    assert is_available(supply=1, bookings=bookings, req_start=2, req_end=4) is False


def test_is_available_multiple_overlapping_bookings():
    # Supply 2. Bookings: one on [1, 4), one on [2, 5).
    # On night 2 and 3, demand is 2.
    # Requesting [2, 4) adds a 3rd unit demand, exceeding supply of 2.
    bookings = [(1, 4), (2, 5)]
    assert is_available(supply=2, bookings=bookings, req_start=2, req_end=4) is False


def test_is_available_zero_length_request():
    # req_start == req_end means empty interval. Loop won't run, should return True.
    bookings = [(1, 5)]
    assert is_available(supply=1, bookings=bookings, req_start=3, req_end=3) is True


def test_is_available_request_before_bookings():
    bookings = [(5, 10)]
    assert is_available(supply=1, bookings=bookings, req_start=1, req_end=5) is True


def test_is_available_request_after_bookings():
    bookings = [(1, 5)]
    assert is_available(supply=1, bookings=bookings, req_start=5, req_end=10) is True


def test_is_available_touching_boundaries():
    # Bookings are [1, 3) and [3, 5).
    # Night 3 is free for a request on [3, 4).
    bookings = [(1, 3), (3, 5)]
    assert is_available(supply=1, bookings=bookings, req_start=3, req_end=4) is True


def test_is_available_zero_supply():
    # Supply is 0. Even with no bookings, requesting any night should fail.
    assert is_available(supply=0, bookings=[], req_start=1, req_end=2) is False
