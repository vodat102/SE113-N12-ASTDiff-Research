from target import validate_nightly


def test_validate_nightly_below_minimum_boundary():
    check_in_date = "2023-01-01"
    check_out_date = "2023-01-01"
    is_valid = validate_nightly(check_in_date, check_out_date)
    expected_validity = False
    assert is_valid == expected_validity, "A stay of zero nights should be invalid."


def test_validate_nightly_upper_boundary():
    check_in_date = "2023-01-01"
    check_out_date = "2023-01-31"
    is_valid = validate_nightly(check_in_date, check_out_date)
    expected_validity = True
    assert is_valid == expected_validity, "A stay of thirty nights should be valid."


def test_validate_nightly_stable_case():
    check_in_date = "2023-01-01"
    check_out_date = "2023-01-08"
    is_valid = validate_nightly(check_in_date, check_out_date)
    expected_validity = True
    assert is_valid == expected_validity, "A stay of seven nights should be valid."
