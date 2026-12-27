from target import settle


def test_settle_charge_behavior():
    total_amount = 100
    deposit = 40
    expected_action = "CHARGE"
    expected_amount = 60

    result = settle(total_amount, deposit)

    assert result == (expected_action, expected_amount), "Should charge the remaining positive balance."


def test_settle_boundary_zero_balance():
    total_amount = 50
    deposit = 50
    expected_action = "NONE"
    expected_amount = 0

    result = settle(total_amount, deposit)

    assert result == (expected_action, expected_amount), "Should require no action when the balance is exactly zero."


def test_settle_stable_refund_behavior():
    total_amount = 30
    deposit = 80
    expected_action = "REFUND"
    expected_amount = 50

    result = settle(total_amount, deposit)

    assert result == (expected_action, expected_amount), "Should issue a refund when the deposit exceeds the total."
