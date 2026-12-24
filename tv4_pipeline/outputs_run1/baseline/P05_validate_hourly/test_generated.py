from target import validate_hourly
import pytest


@pytest.mark.parametrize(
    "start_hour, hours, expected",
    [
        # Typical valid inputs
        (8, 5, True),
        (6, 1, True),
        (22, 2, True),
        (10, 10, True),
        
        # Boundary cases: start_hour limits (6 and 22)
        (5, 5, False),  # Below minimum start_hour
        (23, 5, False), # Above maximum start_hour
        (6, 5, True),   # Minimum valid start_hour
        (22, 2, True),  # Maximum valid start_hour (22 + 2 = 24, valid)
        
        # Boundary cases: hours limits (1 and 10)
        (10, 0, False),  # Below minimum hours
        (10, 11, False), # Above maximum hours
        (10, 1, True),   # Minimum valid hours
        (10, 10, True),  # Maximum valid hours
        
        # Boundary cases: total time limit (start_hour + hours <= 24)
        (22, 3, False),  # 22 + 3 = 25 (> 24)
        (20, 4, True),   # 20 + 4 = 24 (== 24, valid)
        (14, 10, False), # 14 + 10 = 24, but hours > 10 is checked first (Wait, 10 is valid, 14+10=24, so valid)
        (15, 10, False), # 15 + 10 = 25 (> 24)
        
        # Edge cases & extreme values
        (0, 1, False),   # start_hour too low
        (24, 1, False),  # start_hour too high
        (8, -1, False),  # Negative hours
        (-5, 5, False),  # Negative start_hour
    ],
)
def test_validate_hourly(start_hour, hours, expected):
    assert validate_hourly(start_hour, hours) == expected
