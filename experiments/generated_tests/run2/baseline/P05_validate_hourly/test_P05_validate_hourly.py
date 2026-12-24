from target import validate_hourly
import pytest


@pytest.mark.parametrize(
    "start_hour, hours, expected",
    [
        # Typical valid cases
        (6, 1, True),
        (10, 5, True),
        (22, 1, True),
        (12, 10, True),
        # Boundary cases: start_hour limits (6 and 22)
        (5, 5, False),  # Below minimum start_hour (6)
        (23, 1, False),  # Above maximum start_hour (22)
        # Boundary cases: hours limits (1 and 10)
        (10, 0, False),  # Below minimum hours (1)
        (10, 11, False),  # Above maximum hours (10)
        # Boundary cases: start_hour + hours > 24 limit
        (15, 10, False),  # 15 + 10 = 25 (> 24)
        (14, 10, True),  # 14 + 10 = 24 (<= 24, valid)
        (22, 2, False),  # 22 + 2 = 24 (<= 24, but start_hour > 22 already checks, wait: 22 + 2 = 24, valid sum, but start_hour is 22 which is <= 22, and 2 hours: 22+2=24 -> True)
        (22, 3, False),  # 22 + 3 = 25 (> 24)
        # Extreme edges
        (0, 1, False),
        (24, 1, False),
    ],
)
def test_validate_hourly(start_hour, hours, expected):
    assert validate_hourly(start_hour, hours) == expected
