from target import validate_nightly


def test_validate_nightly_stable_case():
    check_in = "2023-01-01"
    check_out = "2023-01-10"
    expected_result = True
    actual_result = validate_nightly(check_in, check_out)
    assert actual_result == expected_result, f"Expected {expected_result} for a stable nightly stay of 9 days, but got {actual_result}"


def test_validate_nightly_new_upper_boundary():
    check_in = "2023-01-01"
    check_out = "2023-01-31"
    expected_result = True
    actual_result = validate_nightly(check_in, check_out)
    assert actual_result == expected_result, f"Expected {expected_result} for the new upper boundary stay of 30 days, but got {actual_result}"


def test_validate_nightly_exceeded_upper_boundary():
    check_in = "2023-01-01"
    check_out = "2023-02-01"
    expected_result = False
    actual_result = validate_nightly(check_in, check_out)
    assert actual_result == expected_result, f"Expected {expected_result} for an exceeded stay of 31 days, but got {actual_result}"
