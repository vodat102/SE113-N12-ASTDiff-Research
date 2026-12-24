import pytest
from target import validate_nightly


def test_validate_nightly_extended_boundary_29_nights():
    """Verify that a 29-night stay is accepted under the new BR-03 rule."""
    check_in_date = "2023-02-01"
    check_out_date = "2023-03-02"
    expected_validity = True

    is_valid = validate_nightly(check_in_date, check_out_date)

    assert is_valid == expected_validity, "A 29-night stay should be valid under the updated 30-night limit."


def test_validate_nightly_unchanged_behavior_standard_stay():
    """Verify that a standard 14-night stay remains valid under the unchanged behavior rule."""
    check_in_date = "2023-06-01"
    check_out_date = "2023-06-15"
    expected_validity = True

    is_valid = validate_nightly(check_in_date, check_out_date)

    assert is_valid == expected_validity, "A standard 14-night stay must remain valid."
