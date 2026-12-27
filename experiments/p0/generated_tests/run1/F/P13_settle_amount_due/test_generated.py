from target import settle


def test_settle_positive_balance():
    total_amount = 100
    deposit_amount = 40
    expected_result = ("CHARGE", 60)
    actual_result = settle(total_amount, deposit_amount)
    assert actual_result == expected_result, f"Expected {expected_result}, got {actual_result}"


def test_settle_exact_payment():
    total_amount = 100
    deposit_amount = 100
    expected_result = ("NONE", 0)
    actual_result = settle(total_amount, deposit_amount)
    assert actual_result == expected_result, f"Expected {expected_result}, got {actual_result}"


def test_settle_overpayment_refund():
    total_amount = 100
    deposit_amount = 150
    expected_result = ("REFUND", 50)
    actual_result = settle(total_amount, deposit_amount)
    assert actual_result == expected_result, f"Expected {expected_result}, got {actual_result}"
