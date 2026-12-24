from target import settle


def test_settle_refund_when_deposit_exceeds_total():
    total_amount = 50
    deposit = 100
    expected_status = "REFUND"
    expected_amount = 50

    status, amount = settle(total_amount, deposit)

    assert status == expected_status, "Status should be REFUND when deposit exceeds total."
    assert amount == expected_amount, "Amount should reflect the absolute positive magnitude of the refund."


def test_settle_charge_when_total_exceeds_deposit():
    total_amount = 100
    deposit = 60
    expected_status = "CHARGE"
    expected_amount = 40

    status, amount = settle(total_amount, deposit)

    assert status == expected_status, "Status should be CHARGE when total exceeds deposit."
    assert amount == expected_amount, "Amount should reflect the remaining balance due."
