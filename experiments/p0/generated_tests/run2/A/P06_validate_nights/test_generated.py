import pytest
from target import validate_nightly


def test_validate_nightly_below_lower_boundary():
    check_in_date = "2023-01-01"
    check_out_date = "2023-01-01"
    expected_is_valid = False

    actual_is_valid = validate_nightly(check_in_date, check_out_date)

    assert actual_is_valid == expected_is_valid, "A stay of zero nights should be invalid."


def test_validate_nightly_at_lower_boundary():
    check_in_date = "2023-01-01"
    check_out_date = "2023-01-02"
    expected_is_valid = True

    actual_is_valid = validate_nightly(check_in_date, check_out_date)

    assert actual_is_valid == expected_is_valid, "A stay of exactly one night should be valid."


def test_validate_nightly_stable_case():
    check_in_date = "2023-01-01"
    check_out_date = "2023-01-06"
    expected_is_valid = True

    actual_is_valid = validate_nightly(check_in_date, check_out_date)

    assert actual_is_valid == expected_is_valid, "A stay of five nights should be valid."
