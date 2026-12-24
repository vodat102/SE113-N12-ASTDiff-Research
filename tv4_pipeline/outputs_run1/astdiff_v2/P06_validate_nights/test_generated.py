from datetime import date
from target import validate_nightly


def test_validate_nightly_boundary_thirty_nights():
    check_in_date = date(2023, 10, 1)
    check_out_date = date(2023, 10, 31)
    is_valid = validate_nightly(check_in_date, check_out_date)
    expected_validity = True
    assert is_valid == expected_validity, "A stay of exactly 30 nights must be accepted as valid under BR-03."


def test_validate_nightly_within_range():
    check_in_date = date(2023, 10, 1)
    check_out_date = date(2023, 10, 15)
    is_valid = validate_nightly(check_in_date, check_out_date)
    expected_validity = True
    assert is_valid == expected_validity, "A stay of 14 nights must remain valid under unchanged behavior rules."
