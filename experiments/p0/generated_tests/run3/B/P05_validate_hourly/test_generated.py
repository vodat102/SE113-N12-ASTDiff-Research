from target import validate_hourly
import pytest


def test_validate_hourly_boundary_exceeds_day_limit():
    start_hour = 20
    hours = 5
    is_valid = validate_hourly(start_hour, hours)
    expected_valid = False
    assert is_valid == expected_valid, "Expected validation to fail when start_hour plus hours exceeds twenty four"


def test_validate_hourly_boundary_exact_day_limit():
    start_hour = 14
    hours = 10
    is_valid = validate_hourly(start_hour, hours)
    expected_valid = True
    assert is_valid == expected_valid, "Expected validation to succeed when start_hour plus hours equals twenty four"


def test_validate_hourly_stable_case():
    start_hour = 10
    hours = 5
    is_valid = validate_hourly(start_hour, hours)
    expected_valid = True
    assert is_valid == expected_valid, "Expected validation to succeed for standard valid start_hour and hours"
