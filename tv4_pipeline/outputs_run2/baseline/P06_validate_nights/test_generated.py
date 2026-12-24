from datetime import date
from target import validate_nightly, nights_between


def test_nights_between_basic():
    # Typical case
    assert nights_between("2023-10-01", "2023-10-05") == 4


def test_validate_nightly_typical():
    # Typical valid stay (e.g., 5 nights)
    assert validate_nightly("2023-10-01", "2023-10-06") is True


def test_validate_nightly_lower_boundary():
    # Minimum valid stay: 1 night (BR-03)
    assert validate_nightly("2023-10-01", "2023-10-02") is True


def test_validate_nightly_upper_boundary():
    # Maximum valid stay: 30 nights (BR-03)
    assert validate_nightly("2023-10-01", "2023-10-31") is True


def test_validate_nightly_below_lower_boundary():
    # Invalid stay: 0 nights (check_in equals check_out)
    assert validate_nightly("2023-10-01", "2023-10-01") is False


def test_validate_nightly_negative_nights():
    # Invalid stay: check_out before check_in
    assert validate_nightly("2023-10-05", "2023-10-01") is False


def test_validate_nightly_above_upper_boundary():
    # Invalid stay: 31 nights (exceeds BR-03 limit)
    assert validate_nightly("2023-10-01", "2023-11-01") is False


def test_validate_nightly_leap_year():
    # Valid stay crossing February in a leap year (e.g., Feb 28 to Mar 1 = 2 nights)
    assert validate_nightly("2024-02-28", "2024-03-01") is True
