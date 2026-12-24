from target import settle


def test_settle_refund_due():
    total = 50
    deposit_paid = 100
    expected_status = "REFUND"
    expected_amount = 50

    actual_status, actual_amount = settle(total, deposit_paid)

    assert actual_status == expected_status, "Status should be REFUND when deposit exceeds total"
    assert actual_amount == expected_amount, "Amount should reflect the absolute value of the negative balance"


def test_settle_zero_balance():
    total = 100
    deposit_paid = 100
    expected_status = "NONE"
    expected_amount = 0

    actual_status, actual_amount = settle(total, deposit_paid)

    assert actual_status == expected_status, "Status should be NONE when total equals deposit"
    assert actual_amount == expected_amount, "Amount should be zero when account is balanced"
