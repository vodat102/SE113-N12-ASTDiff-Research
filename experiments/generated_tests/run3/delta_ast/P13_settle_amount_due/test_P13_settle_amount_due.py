import pytest
from target import settle


@pytest.mark.parametrize(
    "total, deposit_paid, expected_status, expected_amount",
    [
        (100, 150, "REFUND", 50),
    ],
)
def test_settle_overpayment_triggers_refund(
    total, deposit_paid, expected_status, expected_amount
):
    """Verify that when deposit paid exceeds total, a REFUND status is returned with the absolute difference."""
    EXCESS_PAYMENT_STATUS_INDEX = 0
    EXCESS_PAYMENT_AMOUNT_INDEX = 1

    result = settle(total, deposit_paid)

    assert (
        result[EXCESS_PAYMENT_STATUS_INDEX] == expected_status
    ), f"Expected status {expected_status} for overpayment, but got {result[EXCESS_PAYMENT_STATUS_INDEX]}"
    assert (
        result[EXCESS_PAYMENT_AMOUNT_INDEX] == expected_amount
    ), f"Expected refund amount {expected_amount}, but got {result[EXCESS_PAYMENT_AMOUNT_INDEX]}"


@pytest.mark.parametrize(
    "total, deposit_paid, expected_status, expected_amount",
    [
        (100, 100, "NONE", 0),
        (150, 50, "CHARGE", 100),
    ],
)
def test_settle_unchanged_behaviors(
    total, deposit_paid, expected_status, expected_amount
):
    """Verify that exact payments and underpayments retain their original settlement logic."""
    STATUS_INDEX = 0
    AMOUNT_INDEX = 1

    result = settle(total, deposit_paid)

    assert (
        result[STATUS_INDEX] == expected_status
    ), f"Expected status {expected_status} for total={total} and deposit={deposit_paid}, but got {result[STATUS_INDEX]}"
    assert (
        result[AMOUNT_INDEX] == expected_amount
    ), f"Expected amount {expected_amount} for total={total} and deposit={deposit_paid}, but got {result[AMOUNT_INDEX]}"
