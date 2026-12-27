from target import settle


def test_settle_charges_remaining_balance():
    total_amount = 100
    deposit_amount = 40
    expected_action = "CHARGE"
    expected_amount = 60

    result = settle(total_amount, deposit_amount)

    assert result == (expected_action, expected_amount), f"Expected total due to result in a charge, but got {result}"


def test_settle_boundary_exact_payment():
    total_amount = 50
    deposit_amount = 50
    expected_action = "NONE"
    expected_amount = 0

    result = settle(total_amount, deposit_amount)

    assert result == (expected_action, expected_amount), f"Expected exact payment to result in no further action, but got {result}"


def test_settle_stable_overpayment_refund():
    total_amount = 30
    deposit_amount = 80
    expected_action = "REFUND"
    expected_amount = 50

    result = settle(total_amount, deposit_amount)

    assert result == (expected_action, expected_amount), f"Expected overpayment to result in a refund, but got {result}"
