from target import validate_nightly


def test_validate_nightly_lower_bound_one_night():
    check_in = "2023-01-01"
    check_out = "2023-01-02"
    expected_valid = True
    result = validate_nightly(check_in, check_out)
    assert result == expected_valid, "A stay of 1 night should be valid."


def test_validate_nightly_new_upper_bound_thirty_nights():
    check_in = "2023-01-01"
    check_out = "2023-01-31"
    expected_valid = True
    result = validate_nightly(check_in, check_out)
    assert result == expected_valid, "A stay of 30 nights should be valid under the updated BR-03 rule."


def test_validate_nightly_exceeded_bound_thirty_one_nights():
    check_in = "2023-01-01"
    check_out = "2023-02-01"
    expected_valid = False
    result = validate_nightly(check_in, check_out)
    assert result == expected_valid, "A stay of 31 nights should exceed the maximum allowed duration."
