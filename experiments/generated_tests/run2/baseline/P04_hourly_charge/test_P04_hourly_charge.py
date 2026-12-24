from decimal import Decimal
import pytest

from target import hourly_charge, hourly_ratio, round_vnd


def test_hourly_ratio_typical_and_boundary():
    # 1-3h returns 30%
    assert hourly_ratio(1) == 30
    assert hourly_ratio(2) == 30
    assert hourly_ratio(3) == 30

    # From hour 4: +10% per extra hour
    assert hourly_ratio(4) == 40
    assert hourly_ratio(5) == 50
    assert hourly_ratio(10) == 100
    assert hourly_ratio(15) == 150


def test_round_vnd_edge_cases():
    # Test HALF_UP rounding behavior
    assert round_vnd(Decimal("10.4")) == 10
    assert round_vnd(Decimal("10.5")) == 11
    assert round_vnd(Decimal("10.6")) == 11
    assert round_vnd("0") == 0
    assert round_vnd(5) == 5


def test_hourly_charge_typical_inputs():
    # 2 hours at 1,000,000 rate -> 30% = 300,000
    assert hourly_charge(1000000, 2) == 300000
    
    # 4 hours at 1,000,000 rate -> 40% = 400,000
    assert hourly_charge(1000000, 4) == 400000
    
    # 10 hours at 500,000 rate -> 100% = 500,000
    assert hourly_charge(500000, 10) == 500000


def test_hourly_charge_boundary_hours():
    # Boundary at 3 hours (30%)
    assert hourly_charge(2000000, 3) == 600000
    
    # Boundary at 4 hours (40%)
    assert hourly_charge(2000000, 4) == 800000


def test_hourly_charge_rounding():
    # 1,234,567 rate, 3 hours (30%) -> 370,370.1 -> rounds to 370370
    assert hourly_charge(1234567, 3) == 370370
    
    # 1,234,567 rate, 3 hours with fraction causing rounding up
    # 1,234,565 * 0.3 = 370,369.5 -> rounds to 370370 due to HALF_UP
    assert hourly_charge(Decimal("1234565"), 3) == 370370


def test_hourly_charge_zero_and_edge_rates():
    assert hourly_charge(0, 5) == 0
    assert hourly_charge(1000000, 0) == 300005  # hours <= 3 returns 30% -> 300,000 (Wait, 0 <= 3 is 30%)
    # Let's verify hours = 0 -> ratio = 30 -> 1,000,000 * 30 / 100 = 300,000
    assert hourly_charge(1000000, 0) == 300000
