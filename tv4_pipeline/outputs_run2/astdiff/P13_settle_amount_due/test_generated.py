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
    """Verify that an overpayment correctly returns a REFUND status and the refund amount."""
    result = settle(total, deposit_paid)
    assert result == (expected_status, expected_amount), (
        f"Expected overpayment of total={total} with deposit={deposit_paid} "
        f"to result in ('REFUND', {expected_amount}), but got {result}"
    )


@pytest.mark.parametrize(
    "total, deposit_paid, expected_status, expected_amount",
    [
        (100, 100, "NONE", 0),
    ],
)
def test_settle_exact_payment_returns_none(
    total, deposit_paid, expected_status, expected_amount
):
    """Verify that an exact payment returns NONE status and zero amount."""
    result = settle(total, deposit_paid)
    assert result == (expected_status, expected_amount), (
        f"Expected exact payment of total={total} with deposit={deposit_paid} "
        f"to result in ('NONE', 0), but got {result}"
    )


@pytest.mark.parametrize(
    "total, deposit_paid, expected_status, expected_amount",
    [
        (150, 100, "CHARGE", 50),
    ],
)
def test_settle_underpayment_returns_charge(
    total, deposit_paid, expected_status, expected_amount
):
    """Verify that an underpayment correctly returns a CHARGE status and the remaining balance."""
    result = settle(total, deposit_paid)
    assert result == (expected_status, expected_amount), (
        f"Expected underpayment of total={total} with deposit={deposit_paid} "
        f"to result in ('CHARGE', {expected_amount}), but got {result}"
    )
