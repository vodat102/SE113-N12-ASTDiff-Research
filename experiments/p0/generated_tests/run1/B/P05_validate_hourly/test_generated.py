from target import validate_hourly
import pytest


def test_validate_hourly_boundary_exceeds_day_limit():
    start_hour = 20
    hours = 5
    expected_result = False

    actual_result = validate_hourly(start_hour, hours)

    assert actual_result == expected_result, f"Expected {expected_result} when start_hour plus hours exceeds twenty-four, but got {actual_result}"


def test_validate_hourly_stable_within_day_limit():
    start_hour = 10
    hours = 5
    expected_result = True

    actual_result = validate_hourly(start_hour, hours)

    assert actual_result == expected_result, f"Expected {expected_result} when schedule is valid within the day limit, but got {actual_result}"


def test_validate_hourly_boundary_exact_day_limit():
    start_hour = 14
    hours = 10
    expected_result = True

    actual_result = validate_hourly(start_hour, hours)

    assert actual_result == expected_result, f"Expected {expected_result} when start_hour plus hours exactly equals twenty-four, but got {actual_result}"
