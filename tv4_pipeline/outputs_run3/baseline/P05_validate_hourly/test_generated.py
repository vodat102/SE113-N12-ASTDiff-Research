from target import validate_hourly
import pytest


@pytest.mark.parametrize(
    "start_hour, hours, expected",
    [
        # Typical valid inputs
        (8, 4, True),
        (6, 1, True),
        (22, 2, True),
        (12, 10, True),
        
        # start_hour boundary tests
        (5, 5, False),   # Just below minimum start_hour (6)
        (6, 5, True),    # Minimum valid start_hour
        (22, 2, True),   # Maximum valid start_hour
        (23, 2, False),  # Just above maximum start_hour (22)
        
        # hours boundary tests
        (10, 0, False),  # Just below minimum hours (1)
        (10, 1, True),   # Minimum valid hours
        (10, 10, True),  # Maximum valid hours
        (10, 11, False), # Just above maximum hours (10)
        
        # start_hour + hours boundary tests (limit is 24)
        (20, 4, True),   # Exact limit: 20 + 4 = 24
        (20, 5, False),  # Exceeds limit: 20 + 5 = 25
        (22, 2, True),   # Exact limit: 22 + 2 = 24
        (22, 3, False),  # Exceeds limit: 22 + 3 = 25
        
        # Extreme invalid inputs
        (0, 1, False),
        (-1, 5, False),
        (25, 1, False),
        (10, -5, False),
        (10, 100, False),
    ],
)
def test_validate_hourly(start_hour, hours, expected):
    assert validate_hourly(start_hour, hours) == expected
