from target import validate_nightly


def test_validate_nightly_boundary_case_thirty_nights():
    check_in_date = "2023-01-01"
    check_out_date = "2023-01-31"
    expected_valid = True

    is_valid = validate_nightly(check_in_date, check_out_date)

    assert is_valid == expected_valid, "A 30-night stay should be valid under the new upper bound"


def test_validate_nightly_stable_case_twenty_eight_nights():
    check_in_date = "2023-01-01"
    check_out_date = "2023-01-29"
    expected_valid = True

    is_valid = validate_nightly(check_in_date, check_out_date)

    assert is_valid == expected_valid, "A 28-night stay should remain valid"


def test_validate_nightly_boundary_case_thirty_one_nights():
    check_in_date = "2023-01-01"
    check_out_date = "2023-02-01"
    expected_valid = False

    is_valid = validate_nightly(check_in_date, check_out_date)

    assert is_valid == expected_valid, "A 31-night stay should exceed the new maximum limit and be invalid"
