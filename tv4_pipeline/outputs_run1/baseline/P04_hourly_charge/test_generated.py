from decimal import Decimal
import pytest
from target import hourly_charge, hourly_ratio, round_vnd


@pytest.mark.parametrize(
    "hours,expected_ratio",
    [
        (1, 30),
        (2, 30),
        (3, 30),
        (4, 40),
        (5, 50),
        (10, 100),
        (12, 120),  # beyond typical range to ensure formula scales
    ],
)
def test_hourly_ratio_cases(hours, expected_ratio):
    assert hourly_ratio(hours) == expected_ratio


@pytest.mark.parametrize(
    "value,expected",
    [
        (Decimal("1.4"), 1),
        (Decimal("1.5"), 2),
        (Decimal("2.6"), 3),
        (0, 0),
    ],
)
def test_round_vnd_cases(value, expected):
    assert round_vnd(value) == expected


@pytest.mark.parametrize(
    "nightly_rate,hours,expected",
    [
        # Typical inputs
        (1000, 3, 300),   # 30% of 1000
        (1000, 4, 400),   # 40% of 1000
        (1000, 10, 1000), # 100% of 1000
        
        # Boundary cases for hours (min standard hours)
        (500000, 1, 150000),
        (500000, 3, 150000),
        
        # Boundary cases for hours (stepping up)
        (500000, 4, 200000),
        
        # Rate types (string input to Decimal conversion check)
        ("1000000", 2, 300000),
        (Decimal("1000000"), 5, 500000),
        
        # Rounding half-up behavior check
        (1505, 3, 452),   # 30% of 1505 = 451.5 -> rounds to 452
        (1504, 3, 451),   # 30% of 1504 = 451.2 -> rounds to 451
        
        # Zero rate edge case
        (0, 5, 0),
    ],
)
def test_hourly_charge_comprehensive(nightly_rate, hours, expected):
    assert hourly_charge(nightly_rate, hours) == expected
