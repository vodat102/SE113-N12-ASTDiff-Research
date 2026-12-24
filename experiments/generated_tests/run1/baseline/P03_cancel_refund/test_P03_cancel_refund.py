from decimal import Decimal
import pytest

from target import calc_refund, refund_percent, round_vnd


@pytest.mark.parametrize(
    "deposit_paid, hours_left, expected",
    [
        # 100% refund cases (hours_left >= 24)
        (1000, 24, 1000),
        (1000, 48, 1000),
        (Decimal("1500.5"), 24, 1501),  # Test rounding up for 100%
        (Decimal("1500.4"), 24, 1500),  # Test rounding down for 100%
        # 50% refund cases (12 <= hours_left < 24)
        (1000, 12, 500),
        (1000, 23.9, 500),
        (Decimal("1001"), 12, 501),  # 1001 * 50 / 100 = 500.5 -> 501 (ROUND_HALF_UP)
        (Decimal("1003"), 12, 502),  # 1003 * 50 / 100 = 501.5 -> 502 (ROUND_HALF_UP)
        (Decimal("1002"), 12, 501),  # 1002 * 50 / 100 = 501.0 -> 501
        # 0% refund cases (hours_left < 12)
        (1000, 11.9, 0),
        (1000, 0, 0),
        (1000, -5, 0),
        (5000.75, 5, 0),
        # Zero deposit cases
        (0, 24, 0),
        (0, 12, 0),
        (0, 5, 0),
    ],
)
def test_calc_refund_standard_cases(deposit_paid, hours_left, expected):
    assert calc_refund(deposit_paid, hours_left) == expected


@pytest.mark.parametrize(
    "hours_left, expected_percent",
    [
        (25, 100),
        (24, 100),
        (23.99, 50),
        (12, 50),
        (11.99, 0),
        (0, 0),
        (-10, 0),
    ],
)
def test_refund_percent_boundaries(hours_left, expected_percent):
    assert refund_percent(hours_left) == expected_percent


@pytest.mark.parametrize(
    "input_value, expected_rounded",
    [
        ("1.4", 1),
        ("1.5", 2),
        ("2.5", 3),
        ("-1.5", -1),  # Decimal ROUND_HALF_UP behavior with negative numbers
        ("0", 0),
    ],
)
def test_round_vnd_edge_cases(input_value, expected_rounded):
    assert round_vnd(input_value) == expected_rounded
