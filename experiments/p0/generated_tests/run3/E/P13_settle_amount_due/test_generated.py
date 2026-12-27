from target import settle


def test_settle_positive_balance():
    total = 100
    deposit_paid = 40
    expected_status = "CHARGE"
    expected_amount = 60

    result = settle(total, deposit_paid)

    assert result[0] == expected_status, f"Expected status {expected_status}, got {result[0]}"
    assert result[1] == expected_amount, f"Expected amount {expected_amount}, got {result[1]}"


def test_settle_exact_zero_balance_boundary():
    total = 100
    deposit_paid = 100
    expected_status = "NONE"
    expected_amount = 0

    result = settle(total, deposit_paid)

    assert result[0] == expected_status, f"Expected status {expected_status}, got {result[0]}"
    assert result[1] == expected_amount, f"Expected amount {expected_amount}, got {result[1]}"


def test_settle_negative_balance_refund():
    total = 100
    deposit_paid = 150
    expected_status = "REFUND"
    expected_amount = 50

    result = settle(total, deposit_paid)

    assert result[0] == expected_status, f"Expected status {expected_status}, got {result[0]}"
    assert result[1] == expected_amount, f"Expected amount {expected_amount}, got {result[1]}"
