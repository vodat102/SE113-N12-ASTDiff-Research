from datetime import date
from target import validate_nightly, nights_between


def test_validate_nightly_typical():
    # Typical stay of 5 nights
    assert validate_nightly("2023-10-01", "2023-10-06") is True


def test_validate_nightly_lower_boundary_valid():
    # Exactly 1 night (minimum allowed)
    assert validate_nightly("2023-10-01", "2023-10-02") is True


def test_validate_nightly_upper_boundary_valid():
    # Exactly 30 nights (maximum allowed)
    assert validate_nightly("2023-10-01", "2023-10-31") is True


def test_validate_nightly_lower_boundary_invalid():
    # 0 nights (same day check-in and check-out)
    assert validate_nightly("2023-10-01", "2023-10-01") is False


def test_validate_nightly_negative_nights():
    # Check-out before check-in
    assert validate_nightly("2023-10-05", "2023-10-01") is False


def test_validate_nightly_upper_boundary_invalid():
    # 31 nights (exceeds maximum by 1)
    assert validate_nightly("2023-10-01", "2023-11-01") is False


def test_validate_nightly_far_future():
    # Extremely long stay (e.g., 100 nights)
    assert validate_nightly("2023-01-01", "2023-04-11") is False


def test_nights_between_helper():
    # Direct test for the helper function to ensure it behaves correctly
    assert nights_between("2023-01-01", "2023-01-10") == 9
