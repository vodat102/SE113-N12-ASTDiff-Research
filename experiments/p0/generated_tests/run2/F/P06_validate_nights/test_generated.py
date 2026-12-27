from target import validate_nightly


def test_validate_nightly_stable_case():
    expected_is_valid = True
    actual_is_valid = validate_nightly("2026-06-01", "2026-06-26")
    assert actual_is_valid == expected_is_valid, f"Expected {expected_is_valid} for a stable stay duration, but got {actual_is_valid}"


def test_validate_nightly_boundary_case_max_allowed():
    expected_is_valid = True
    actual_is_valid = validate_nightly("2026-06-01", "2026-07-01")
    assert actual_is_valid == expected_is_valid, f"Expected {expected_is_valid} for the new upper bound stay duration of thirty days, but got {actual_is_valid}"


def test_validate_nightly_boundary_case_exceeded():
    expected_is_valid = False
    actual_is_valid = validate_nightly("2026-06-01", "2026-07-02")
    assert actual_is_valid == expected_is_valid, f"Expected {expected_is_valid} for a stay duration exceeding the maximum limit, but got {actual_is_valid}"
