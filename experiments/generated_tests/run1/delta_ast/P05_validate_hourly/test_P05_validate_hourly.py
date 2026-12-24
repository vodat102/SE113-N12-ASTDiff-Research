import pytest
from target import validate_hourly


@pytest.mark.parametrize(
    "start_hour, hours, expected_valid",
    [
        # Behavior Contrast: Exceeds 24-hour limit
        (20, 5, False),
        (22, 3, False),
        
        # Boundary & Edge Cases: Exactly at the 24-hour limit
        (20, 4, True),
        
        # Unchanged Behavior: Valid configurations within limit and ranges
        (8, 5, True),
        (22, 2, True),
        
        # Unchanged Behavior: Outside start_hour range [6, 22]
        (5, 3, False),
        (23, 1, False),
        
        # Unchanged Behavior: Outside hours range [1, 10]
        (10, 0, False),
        (10, 11, False),
    ],
)
def test_validate_hourly_scenarios(start_hour, hours, expected_valid):
    """Test various scheduling scenarios for validate_hourly including midnight rollover limits."""
    result = validate_hourly(start_hour, hours)
    assert result == expected_valid, (
        f"Failed for start_hour={start_hour} and hours={hours}: "
        f"expected {expected_valid}, got {result}"
    )
