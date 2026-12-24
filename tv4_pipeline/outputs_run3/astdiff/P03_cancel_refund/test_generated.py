import pytest
from target import calc_refund


@pytest.mark.parametrize(
    "deposit_paid, hours_left, expected_refund",
    [
        (100000, 15, 50000),
        (200000, 12, 100000),
    ],
)
def test_calc_refund_updated_tier_between_12_and_24_hours(deposit_paid, hours_left, expected_refund):
    """Verify that cancellations between 12 and 24 hours now receive a 50% refund."""
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, (
        f"Expected refund of {expected_refund} for deposit {deposit_paid} with {hours_left} hours left, "
        f"but got {actual_refund}."
    )


@pytest.mark.parametrize(
    "deposit_paid, hours_left, expected_refund",
    [
        (100000, 24, 100000),
        (100000, 10, 0),
    ],
)
def test_calc_refund_unchanged_behavior(deposit_paid, hours_left, expected_refund):
    """Verify that boundary behaviors outside the 12-24 hour window remain unchanged (100% for >=24h, 0% for <12h)."""
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, (
        f"Expected unchanged refund behavior of {expected_refund} for deposit {deposit_paid} with {hours_left} hours left, "
        f"but got {actual_refund}."
    )
