from target import validate_nightly


def test_validate_nightly_boundary_new_upper_limit():
    check_in_date = "2026-01-01"
    check_out_date = "2026-01-31"
    expected_result = True
    actual_result = validate_nightly(check_in_date, check_out_date)
    assert actual_result == expected_result, f"Expected nightly stay of 30 days to be valid, got {actual_result}"


def test_validate_nightly_stable_within_limit():
    check_in_date = "2026-01-01"
    check_out_date = "2026-01-15"
    expected_result = True
    actual_result = validate_nightly(check_in_date, check_out_date)
    assert actual_result == expected_result, f"Expected nightly stay of 14 days to be valid, got {actual_result}"


def test_validate_nightly_boundary_exceeded_limit():
    check_in_date = "2026-01-01"
    check_out_date = "2026-02-01"
    expected_result = False
    actual_result = validate_nightly(check_in_date, check_out_date)
    assert actual_result == expected_result, f"Expected nightly stay of 31 days to be invalid, got {actual_result}"
