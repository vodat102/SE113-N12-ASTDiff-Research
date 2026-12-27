import pytest
from target import calc_refund


def test_calc_refund_boundary_hours_twelve():
    deposit_paid = 1000
    hours_left = 12
    expected_refund = 500
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, f"Expected refund of {expected_refund} for 12 hours left, but got {actual_refund}"


def test_calc_refund_stable_hours_twenty_four():
    deposit_paid = 1000
    hours_left = 24
    expected_refund = 1000
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, f"Expected refund of {expected_refund} for 24 hours left, but got {actual_refund}"


def test_calc_refund_stable_hours_below_twelve():
    deposit_paid = 1000
    hours_left = 11
    expected_refund = 0
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, f"Expected refund of {expected_refund} for 11 hours left, but got {actual_refund}"
