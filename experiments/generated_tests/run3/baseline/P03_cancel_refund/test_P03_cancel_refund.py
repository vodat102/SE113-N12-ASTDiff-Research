from decimal import Decimal
import pytest
from target import calc_refund, refund_percent, round_vnd


@pytest.mark.parametrize(
    "x, expected",
    [
        (Decimal("10.0"), 10),
        (Decimal("10.4"), 10),
        (Decimal("10.5"), 11),
        (Decimal("10.6"), 11),
        (0, 0),
        (5.5, 6),
        ("20.5", 21),
        ("-10.5", -10),  # Decimal ROUND_HALF_UP behavior for negative numbers (-10.5 -> -10)
    ],
)
def test_round_vnd(x, expected):
    assert round_vnd(x) == expected


@pytest.mark.parametrize(
    "hours_left, expected",
    [
        (24, 100),
        (48, 100),
        (100.5, 100),
        (23.9, 50),
        (12, 50),
        (18, 50),
        (11.9, 0),
        (0, 0),
        (-5, 0),
    ],
)
def test_refund_percent(hours_left, expected):
    assert refund_percent(hours_left) == expected


@pytest.mark.parametrize(
    "deposit_paid, hours_left, expected",
    [
        # Full refund tier (hours_left >= 24)
        (100000, 24, 100000),
        (100000, 48, 100000),
        ("50000.50", 25, 50001),
        
        # Half refund tier (12 <= hours_left < 24)
        (100000, 12, 50000),
        (100000, 23.9, 50000),
        ("100000", 18, 50000),
        
        # No refund tier (hours_left < 12)
        (100000, 11.9, 0),
        (100000, 0, 0),
        (100000, -1, 0),
        
        # Rounding scenarios with HALF_UP
        (105, 12, 53),     # 105 * 0.5 = 52.5 -> rounds to 53
        (104, 12, 52),     # 104 * 0.5 = 52.0 -> rounds to 52
        (33333, 24, 33333), # 33333 * 1.0 = 33333
        (3, 12, 2),        # 3 * 0.5 = 1.5 -> rounds to 2
        (1, 12, 1),        # 1 * 0.5 = 0.5 -> rounds to 1
    ],
)
def test_calc_refund(deposit_paid, hours_left, expected):
    assert calc_refund(deposit_paid, hours_left) == expected
