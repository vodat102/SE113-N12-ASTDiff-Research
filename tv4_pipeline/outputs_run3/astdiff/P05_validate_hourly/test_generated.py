import pytest
from target import validate_hourly


@pytest.mark.parametrize(
    "start_hour, hours",
    [
        (20, 5),
        (22, 2),
        (15, 10),
    ],
)
def test_validate_hourly_crosses_midnight_boundary_returns_false(start_hour, hours):
    """Ensure scheduling that extends past hour 24 returns False under new rules."""
    result = validate_hourly(start_hour, hours)
    assert result is False, (
        f"Expected validation to fail for start_hour={start_hour} with hours={hours} "
        "because it crosses the 24-hour midnight boundary."
    )


def test_validate_hourly_fits_within_midnight_returns_true():
    """Ensure scheduling that stays within the 24-hour window returns True."""
    start_hour = 10
    hours = 10
    result = validate_hourly(start_hour, hours)
    assert result is True, (
        f"Expected validation to pass for start_hour={start_hour} with hours={hours} "
        "since total hours do not exceed 24."
    )


def test_validate_hourly_exact_midnight_boundary_returns_true():
    """Ensure scheduling that ends exactly at hour 24 returns True."""
    start_hour = 14
    hours = 10
    result = validate_hourly(start_hour, hours)
    assert result is True, (
        f"Expected validation to pass for start_hour={start_hour} with hours={hours} "
        "as it precisely reaches the 24-hour boundary without crossing it."
    )


@pytest.mark.parametrize(
    "start_hour, hours",
    [
        (4, 5),   # start_hour too early (< 6)
        (23, 2),  # start_hour too late (> 22)
        (10, 0),  # hours less than 1
        (10, 11), # hours greater than 10
    ],
)
def test_validate_hourly_unchanged_invalid_ranges(start_hour, hours):
    """Ensure unchanged guardrails for out-of-bounds hours and start times continue to return False."""
    result = validate_hourly(start_hour, hours)
    assert result is False, (
        f"Expected validation to fail for out-of-bounds inputs: start_hour={start_hour}, hours={hours}."
    )
