from target import validate_nightly


def test_validate_nightly_stable():
    expected_valid = True
    actual_result = validate_nightly("2023-01-01", "2023-01-15")
    assert actual_result == expected_valid, "A stay of 14 nights should be valid under the current behavior."


def test_validate_nightly_boundary_upper():
    expected_valid = True
    actual_result = validate_nightly("2023-01-01", "2023-01-31")
    assert actual_result == expected_valid, "A stay of 30 nights should be valid at the upper boundary."


def test_validate_nightly_boundary_exceeded():
    expected_valid = False
    actual_result = validate_nightly("2023-01-01", "2023-02-01")
    assert actual_result == expected_valid, "A stay of 31 nights should be invalid exceeding the upper boundary."
