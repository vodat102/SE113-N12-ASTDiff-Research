import pytest
from target import validate_nightly


def test_validate_nightly_below_minimum_boundary():
    check_in = "2023-01-01"
    check_out = "2023-01-01"
    expected = False
    result = validate_nightly(check_in, check_out)
    assert result == expected, f"Expected {expected} for zero-night stay, but got {result}"


def test_validate_nightly_minimum_boundary():
    check_in = "2023-01-01"
    check_out = "2023-01-02"
    expected = True
    result = validate_nightly(check_in, check_out)
    assert result == expected, f"Expected {expected} for one-night stay, but got {result}"


def test_validate_nightly_stable_case():
    check_in = "2023-01-01"
    check_out = "2023-01-08"
    expected = True
    result = validate_nightly(check_in, check_out)
    assert result == expected, f"Expected {expected} for seven-night stay, but got {result}"
