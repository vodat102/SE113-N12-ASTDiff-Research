import pytest
from target import settle


def test_settle_refund_required():
    """Verify that an overpayment triggers a refund with the exact positive refund amount."""
    total_cost = 50
    deposit_amount = 100
    expected_status = "REFUND"
    expected_amount = 50

    result = settle(total_cost, deposit_amount)

    assert result == (expected_status, expected_amount), (
        f"Expected overpayment of {deposit_amount} for total {total_cost} "
        f"to result in ('REFUND', {expected_amount}), but got {result}"
    )


@pytest.mark.parametrize(
    "total_cost, deposit_amount, expected_status, expected_amount",
    [
        (100, 50, "CHARGE", 50),
        (50, 50, "NONE", 0),
    ],
)
def test_settle_unchanged_behaviors(
    total_cost, deposit_amount, expected_status, expected_amount
):
    """Verify that positive balances and zero balances maintain their exact legacy behavior."""
    result = settle(total_cost, deposit_amount)

    assert result == (expected_status, expected_amount), (
        f"Settlement for total={total_cost} and deposit={deposit_amount} "
        f"deviated from expected ({expected_status}, {expected_amount}), got {result}"
    )
