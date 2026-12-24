from decimal import Decimal
import pytest

from target import hourly_charge, hourly_ratio, round_vnd


def test_hourly_ratio_typical():
    assert hourly_ratio(1) == 30
    assert hourly_ratio(2) == 30
    assert hourly_ratio(3) == 30
    assert hourly_ratio(4) == 40
    assert hourly_ratio(7) == 70
    assert hourly_ratio(10) == 100


def test_hourly_ratio_boundaries():
    # Boundary at 3 hours (transition from base 30% to extra hours)
    assert hourly_ratio(3) == 30
    assert hourly_ratio(4) == 40


def test_hourly_ratio_extended():
    # Beyond 10 hours as per general formula
    assert hourly_ratio(11) == 110
    assert hourly_ratio(15) == 150


def test_round_vnd_cases():
    assert round_vnd(Decimal("10.4")) == 10
    assert round_vnd(Decimal("10.5")) == 11
    assert round_vnd(10.6) == 11
    assert round_vnd(0) == 0


def test_hourly_charge_typical():
    # Rate: 1,000,000 VND, 2 hours -> 30% -> 300,000 VND
    assert hourly_charge(1000000, 2) == 300000

    # Rate: 1,000,000 VND, 4 hours -> 40% -> 400,000 VND
    assert hourly_charge(1000000, 4) == 400000

    # Rate: 1,000,000 VND, 10 hours -> 100% -> 1,000,000 VND
    assert hourly_charge(1000000, 10) == 1000000


def test_hourly_charge_boundary_hours():
    # 3 hours (30%)
    assert hourly_charge(500000, 3) == 150000
    # 4 hours (40%)
    assert hourly_charge(500000, 4) == 200000


def test_hourly_charge_rounding():
    # Rate: 333,333 VND, 3 hours (30%) -> 99,999.9 -> rounds to 100,000
    assert hourly_charge(333333, 3) == 100000

    # Rate: 333,333 VND, 1 hour (30%) -> 99,999.9 -> rounds to 100,000
    assert hourly_charge(333333, 1) == 100000

    # Rate: 100,000 VND, 1 hour (30%) -> 30,000 VND
    assert hourly_charge(Decimal("100000"), 1) == 30000


def test_hourly_charge_zero_and_edge_rates():
    assert hourly_charge(0, 5) == 0
    assert hourly_charge(1000000, 0) == 300000
