from datetime import date
from target import validate_nightly, nights_between


def test_validate_nightly_typical_stay():
    # Typical stay of 5 nights
    assert validate_nightly("2023-10-01", "2023-10-06") is True


def test_validate_nightly_minimum_boundary():
    # Minimum valid stay: exactly 1 night (BR-03)
    assert validate_nightly("2023-10-01", "2023-10-02") is True


def test_validate_nightly_maximum_boundary():
    # Maximum valid stay: exactly 30 nights (BR-03)
    assert validate_nightly("2023-10-01", "2023-10-31") is True


def test_validate_nightly_below_minimum():
    # Invalid stay: 0 nights (check_in equals check_out)
    assert validate_nightly("2023-10-01", "2023-10-01") is False


def test_validate_nightly_negative_nights():
    # Invalid stay: negative nights (check_out before check_in)
    assert validate_nightly("2023-10-05", "2023-10-01") is False


def test_validate_nightly_above_maximum():
    # Invalid stay: 31 nights (exceeds the 30-night limit)
    assert validate_nightly("2023-10-01", "2023-11-01") is False


def test_validate_nightly_far_exceeds_maximum():
    # Invalid stay: 365 nights
    assert validate_nightly("2023-01-01", "2024-01-01") is False


def test_nights_between_helper():
    # Direct test for the underlying nights_between calculation
    assert nights_between("2023-01-01", "2023-01-10") == 9
