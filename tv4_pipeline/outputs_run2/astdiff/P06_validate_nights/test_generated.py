import pytest
from datetime import date
from target import validate_nightly


@pytest.mark.parametrize(
    "check_in, check_out, expected_validity",
    [
        (date(2023, 10, 1), date(2023, 10, 29), True),
        (date(2023, 10, 1), date(2023, 10, 30), True),
        (date(2023, 10, 1), date(2023, 10, 31), True),
        (date(2023, 10, 1), date(2023, 11, 1), False),
    ],
)
def test_validate_nightly_boundary_expansion(check_in, check_out, expected_validity):
    """Verify the updated upper bound rules for stays spanning 29 to 31 nights."""
    actual_validity = validate_nightly(check_in, check_out)
    assert actual_validity == expected_validity, (
        f"Failed validation for stay from {check_in} to {check_out}: "
        f"expected {expected_validity}, got {actual_validity}"
    )


def test_validate_nightly_standard_duration_allowed():
    """Verify that a standard stay within the historically allowed 1-28 night range remains valid."""
    check_in_date = date(2023, 10, 1)
    check_out_date = date(2023, 10, 15)  # 14 nights
    
    actual_validity = validate_nightly(check_in_date, check_out_date)
    
    assert actual_validity is True, (
        "Standard 14-night stay was incorrectly rejected by validate_nightly."
    )


def test_validate_nightly_invalid_zero_duration_rejected():
    """Verify that zero-length stays continue to be rejected."""
    check_in_date = date(2023, 10, 1)
    check_out_date = date(2023, 10, 1)  # 0 nights
    
    actual_validity = validate_nightly(check_in_date, check_out_date)
    
    assert actual_validity is False, (
        "Zero-night stay was incorrectly accepted by validate_nightly."
    )
