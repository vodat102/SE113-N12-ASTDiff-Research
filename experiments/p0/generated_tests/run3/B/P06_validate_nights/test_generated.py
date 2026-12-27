from target import validate_nightly


def test_validate_nightly_below_minimum_boundary():
    check_in_date = "2023-01-01"
    check_out_date = "2023-01-01"
    expected_is_valid = False

    actual_is_valid = validate_nightly(check_in_date, check_out_date)

    assert actual_is_valid == expected_is_valid, "Stay of zero nights should fail validation"


def test_validate_nightly_stable_case():
    check_in_date = "2023-01-01"
    check_out_date = "2023-01-08"
    expected_is_valid = True

    actual_is_valid = validate_nightly(check_in_date, check_out_date)

    assert actual_is_valid == expected_is_valid, "Stay of seven nights should pass validation"


def test_validate_nightly_above_maximum_boundary():
    check_in_date = "2023-01-01"
    check_out_date = "2023-02-01"
    expected_is_valid = False

    actual_is_valid = validate_nightly(check_in_date, check_out_date)

    assert actual_is_valid == expected_is_valid, "Stay of thirty-one nights should fail validation"
