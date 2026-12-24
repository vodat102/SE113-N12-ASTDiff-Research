import pytest
from target import calc_refund


@pytest.mark.parametrize(
    "deposit_paid, hours_left, expected_refund",
    [
        (1000, 15, 500),
        (1000, 12, 500),
    ],
)
def test_calc_refund_upgraded_tier(deposit_paid, hours_left, expected_refund):
    """Verify that cancellations between 12 and 24 hours receive the upgraded 50% refund."""
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, (
        f"Expected {expected_refund} VND for {hours_left} hours left "
        f"with a deposit of {deposit_paid} VND, but got {actual_refund} VND."
    )


def test_calc_refund_full_refund_unchanged():
    """Verify unchanged behavior: cancellations >= 24 hours receive a 100% refund."""
    deposit_paid = 1000
    hours_left = 24
    expected_refund = 1000

    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, (
        f"Expected full refund of {expected_refund} VND for {hours_left} hours left, "
        f"but got {actual_refund} VND."
    )


def test_calc_refund_zero_refund_unchanged():
    """Verify unchanged behavior: cancellations < 12 hours receive a 0% refund."""
    deposit_paid = 1000
    hours_left = 11
    expected_refund = 0

    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, (
        f"Expected 0 VND refund for {hours_left} hours left, "
        f"but got {actual_refund} VND."
    )
