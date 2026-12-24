from target import settle


def test_settle_overpayment_triggers_refund():
    total = 100
    deposit_paid = 150
    expected_status = "REFUND"
    expected_amount = 50

    status, amount = settle(total, deposit_paid)

    assert status == expected_status, "Overpayment must trigger a REFUND status"
    assert amount == expected_amount, "Refund amount must equal the absolute value of the overpayment"


def test_settle_exact_payment_returns_none():
    total = 100
    deposit_paid = 100
    expected_status = "NONE"
    expected_amount = 0

    status, amount = settle(total, deposit_paid)

    assert status == expected_status, "Balanced payment must return NONE status"
    assert amount == expected_amount, "Balanced payment must return a zero amount"
