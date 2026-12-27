from target import settle


def test_settle_positive_due():
    total = 100
    deposit_paid = 40
    expected_action = "CHARGE"
    expected_amount = 60

    result = settle(total, deposit_paid)

    assert result[0] == expected_action, f"Expected action {expected_action}, but got {result[0]}"
    assert result[1] == expected_amount, f"Expected amount {expected_amount}, but got {result[1]}"


def test_settle_exact_payment_boundary():
    total = 100
    deposit_paid = 100
    expected_action = "NONE"
    expected_amount = 0

    result = settle(total, deposit_paid)

    assert result[0] == expected_action, f"Expected action {expected_action}, but got {result[0]}"
    assert result[1] == expected_amount, f"Expected amount {expected_amount}, but got {result[1]}"


def test_settle_overpayment():
    total = 100
    deposit_paid = 150
    expected_action = "REFUND"
    expected_amount = 50

    result = settle(total, deposit_paid)

    assert result[0] == expected_action, f"Expected action {expected_action}, but got {result[0]}"
    assert result[1] == expected_amount, f"Expected amount {expected_amount}, but got {result[1]}"
