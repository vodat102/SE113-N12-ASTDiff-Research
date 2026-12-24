import pytest
from target import validate_hourly


@pytest.mark.parametrize(
    "start_hour, hours",
    [
        (20, 5),
        (22, 3),
    ],
)
def test_validate_hourly_exceeds_midnight_returns_false(start_hour, hours):
    """Ensure scheduling that extends past the 24-hour limit is blocked."""
    is_valid = validate_hourly(start_hour, hours)
    assert is_valid is False, f"Expected False when schedule starting at {start_hour} for {hours} hours exceeds midnight"


@pytest.mark.parametrize(
    "start_hour, hours",
    [
        (20, 4),
        (14, 10),
    ],
)
def test_validate_hourly_within_or_at_limit_returns_true(start_hour, hours):
    """Ensure scheduling that ends exactly at or within the 24-hour limit is allowed."""
    is_valid = validate_hourly(start_hour, hours)
    assert is_valid is True, f"Expected True when schedule starting at {start_hour} for {hours} hours does not exceed midnight"


def test_validate_hourly_unchanged_start_hour_bounds():
    """Ensure start_hour parameter validation rules remain unaffected."""
    invalid_start_hour = 5
    valid_duration = 2
    is_valid = validate_hourly(invalid_start_hour, valid_duration)
    assert is_valid is False, "Expected False for start_hour below the lower bound of 6"


def test_validate_hourly_unchanged_hours_bounds():
    """Ensure hours parameter validation rules remain unaffected."""
    valid_start_hour = 10
    invalid_duration = 0
    is_valid = validate_hourly(valid_start_hour, invalid_duration)
    assert is_valid is False, "Expected False for hours below the lower bound of 1"
