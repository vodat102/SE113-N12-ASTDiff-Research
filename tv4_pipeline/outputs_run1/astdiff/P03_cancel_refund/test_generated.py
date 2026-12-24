import pytest
from target import calc_refund


@pytest.mark.parametrize(
    "deposit_paid, hours_left, expected_refund",
    [
        (100000, 15, 50000),
        (200000, 12, 100000),
    ],
)
def test_calc_refund_intermediate_notice_period_new_behavior(
    deposit_paid, hours_left, expected_refund
):
    """Verify that cancellations made between 12 and 24 hours in advance

    receive the updated 50% refund rate instead of the old 30% rate.
    """
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, (
        f"Expected {expected_refund} refund for deposit {deposit_paid} "
        f"with {hours_left} hours left, but got {actual_refund}"
    )


@pytest.mark.parametrize(
    "deposit_paid, hours_left, expected_refund",
    [
        (100000, 24, 100000),
        (150000, 8, 0),
    ],
)
def test_calc_refund_unchanged_behavior(
    deposit_paid, hours_left, expected_refund
):
    """Verify that unchanged policies (100% refund for >= 24 hours and

    0% refund for < 12 hours) continue to work correctly.
    """
    actual_refund = calc_refund(deposit_paid, hours_left)
    assert actual_refund == expected_refund, (
        f"Expected {expected_refund} refund for deposit {deposit_paid} "
        f"with {hours_left} hours left, but got {actual_refund}"
    )
