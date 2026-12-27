from target import settle


def test_settle_positive_due():
    total_amount = 100
    deposit = 40
    expected_result = ("CHARGE", 60)

    result = settle(total_amount, deposit)

    assert result == expected_result, f"Expected {expected_result} for positive amount due, but got {result}"


def test_settle_exact_payment():
    total_amount = 100
    deposit = 100
    expected_result = ("NONE", 0)

    result = settle(total_amount, deposit)

    assert result == expected_result, f"Expected {expected_result} for exact payment, but got {result}"


def test_settle_overpayment():
    total_amount = 100
    deposit = 150
    expected_result = ("REFUND", 50)

    result = settle(total_amount, deposit)

    assert result == expected_result, f"Expected {expected_result} for overpayment refund, but got {result}"
