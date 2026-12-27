from target import validate_hourly
import pytest


def test_validate_hourly_boundary_exceeds_day_limit():
    start_hour = 20
    hours = 5
    expected_result = False

    actual_result = validate_hourly(start_hour, hours)

    assert actual_result == expected_result, "Hourly range exceeding the twenty-four hour limit should be invalid"


def test_validate_hourly_boundary_exact_day_limit():
    start_hour = 14
    hours = 10
    expected_result = True

    actual_result = validate_hourly(start_hour, hours)

    assert actual_result == expected_result, "Hourly range ending exactly at the twenty-four hour limit should be valid"


def test_validate_hourly_stable_within_limits():
    start_hour = 8
    hours = 4
    expected_result = True

    actual_result = validate_hourly(start_hour, hours)

    assert actual_result == expected_result, "Hourly range comfortably within all limits should be valid"
