from target import validate_nightly
import pytest


@pytest.mark.parametrize(
    "check_in_date, check_out_date, scenario_description",
    [
        ("2026-06-01", "2026-06-30", "Stay of exactly 29 nights"),
        ("2026-06-01", "2026-07-01", "Stay of exactly 30 nights"),
    ],
)
def test_validate_nightly_expanded_upper_bound_success(check_in_date, check_out_date, scenario_description):
    """Verify that newly permitted stays of 29 and 30 nights return True according to BR-03."""
    is_valid_stay = validate_nightly(check_in_date, check_out_date)
    assert is_valid_stay is True, f"Failed for {scenario_description}: expected True under BR-03, got {is_valid_stay}"


def test_validate_nightly_exceeds_new_limit_failure():
    """Verify that a stay of exactly 31 nights returns False as it exceeds the updated 30-night limit."""
    check_in_date = "2026-06-01"
    check_out_date = "2026-07-02"
    
    is_valid_stay = validate_nightly(check_in_date, check_out_date)
    assert is_valid_stay is False, f"Stay of 31 nights should be invalid under BR-03, got {is_valid_stay}"


@pytest.mark.parametrize(
    "check_in_date, check_out_date, scenario_description",
    [
        ("2026-06-01", "2026-06-15", "Typical stay of 14 nights"),
        ("2026-06-01", "2026-06-02", "Minimum stay of 1 night"),
    ],
)
def test_validate_nightly_unchanged_valid_behavior(check_in_date, check_out_date, scenario_description):
    """Verify that historically valid stays remain valid under the unchanged behavior rules."""
    is_valid_stay = validate_nightly(check_in_date, check_out_date)
    assert is_valid_stay is True, f"Failed for {scenario_description}: expected True, got {is_valid_stay}"
