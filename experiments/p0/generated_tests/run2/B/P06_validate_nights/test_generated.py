from target import validate_nightly


def test_validate_nightly_below_lower_boundary():
    check_in_date = "2024-01-01"
    check_out_date = "2024-01-01"
    expected_validity = False

    actual_validity = validate_nightly(check_in_date, check_out_date)

    assert actual_validity == expected_validity, "A stay of zero nights should fail validation."


def test_validate_nightly_stable_case():
    check_in_date = "2024-01-01"
    check_out_date = "2024-01-15"
    expected_validity = True

    actual_validity = validate_nightly(check_in_date, check_out_date)

    assert actual_validity == expected_validity, "A stay of fourteen nights should pass validation."


def test_validate_nightly_upper_boundary():
    check_in_date = "2024-01-01"
    check_out_date = "2024-01-31"
    expected_validity = True

    actual_validity = validate_nightly(check_in_date, check_out_date)

    assert actual_validity == expected_validity, "A stay of thirty nights should pass validation."
