from target import validate_nightly


def test_validate_nightly_below_minimum():
    check_in_date = "2023-01-01"
    check_out_date = "2023-01-01"
    expected_valid = False

    actual_valid = validate_nightly(check_in_date, check_out_date)

    assert actual_valid == expected_valid, "A stay of zero nights should be invalid"


def test_validate_nightly_upper_boundary():
    check_in_date = "2023-01-01"
    check_out_date = "2023-01-31"
    expected_valid = True

    actual_valid = validate_nightly(check_in_date, check_out_date)

    assert actual_valid == expected_valid, "A stay of thirty nights should be valid at the upper boundary"


def test_validate_nightly_stable_case():
    check_in_date = "2023-01-01"
    check_out_date = "2023-01-08"
    expected_valid = True

    actual_valid = validate_nightly(check_in_date, check_out_date)

    assert actual_valid == expected_valid, "A stay of seven nights should be a valid stable case"
