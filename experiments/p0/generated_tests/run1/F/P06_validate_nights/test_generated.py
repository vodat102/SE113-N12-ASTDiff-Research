from target import validate_nightly


def test_validate_nightly_stable_case():
    expected_valid = True
    actual_result = validate_nightly("2023-01-01", "2023-01-29")
    assert actual_result == expected_valid, "A 28-night stay should be valid."


def test_validate_nightly_boundary_case_upper_limit():
    expected_valid = True
    actual_result = validate_nightly("2023-01-01", "2023-01-31")
    assert actual_result == expected_valid, "A 30-night stay should be valid under the new BR-03 rule."


def test_validate_nightly_boundary_case_out_of_bounds():
    expected_valid = False
    actual_result = validate_nightly("2023-01-01", "2023-02-01")
    assert actual_result == expected_valid, "A 31-night stay should be invalid exceeding the upper bound."
