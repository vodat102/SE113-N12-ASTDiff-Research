from target import validate_nightly


def test_validate_nightly_lower_boundary_invalid():
    check_in_date = "2023-01-01"
    check_out_date = "2023-01-01"
    expected_is_valid = False

    result = validate_nightly(check_in_date, check_out_date)

    assert result == expected_is_valid, "A stay of zero nights should be invalid."


def test_validate_nightly_upper_boundary_valid():
    check_in_date = "2023-01-01"
    check_out_date = "2023-01-31"
    expected_is_valid = True

    result = validate_nightly(check_in_date, check_out_date)

    assert result == expected_is_valid, "A stay of thirty nights should be valid under the updated rules."


def test_validate_nightly_stable_case():
    check_in_date = "2023-01-01"
    check_out_date = "2023-01-08"
    expected_is_valid = True

    result = validate_nightly(check_in_date, check_out_date)

    assert result == expected_is_valid, "A stay of seven nights should remain valid."
