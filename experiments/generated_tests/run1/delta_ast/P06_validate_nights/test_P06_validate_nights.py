import pytest
from target import validate_nightly


@pytest.mark.parametrize(
    "check_in, check_out, description",
    [
        ("2023-01-01", "2023-01-30", "29-night stay"),
        ("2023-01-01", "2023-01-31", "30-night stay"),
    ],
)
def test_validate_nightly_new_allowed_durations(check_in, check_out, description):
    """Test that stays of 29 and 30 nights are accepted under the new BR-03 rule."""
    is_valid = validate_nightly(check_in, check_out)
    assert is_valid is True, f"Expected {description} to be valid under the updated 30-night limit"


def test_validate_nightly_exceeds_new_limit():
    """Test that a 31-night stay is correctly rejected as exceeding the 30-night maximum limit."""
    check_in_date = "2023-01-01"
    check_out_date = "2023-02-01"  # 31 nights
    
    is_valid = validate_nightly(check_in_date, check_out_date)
    assert is_valid is False, "Expected 31-night stay to be rejected as it exceeds the 30-night maximum limit"


@pytest.mark.parametrize(
    "check_in, check_out, description",
    [
        ("2023-01-01", "2023-01-15", "14-night standard stay"),
        ("2023-01-01", "2023-01-01", "0-night stay"),
    ],
)
def test_validate_nightly_unchanged_behavior(check_in, check_out, description):
    """Test that historical behavior for standard valid and invalid short stays remains unchanged."""
    is_valid = validate_nightly(check_in, check_out)
    
    if "14-night" in description:
        assert is_valid is True, f"Expected {description} to remain valid"
    else:
        assert is_valid is False, f"Expected {description} to remain invalid"
