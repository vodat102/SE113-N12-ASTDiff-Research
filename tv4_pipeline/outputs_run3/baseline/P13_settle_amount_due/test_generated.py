from target import settle


def test_settle_charge_typical():
    # Total is greater than deposit, standard charge case
    result = settle(150.0, 100.0)
    assert result == ("CHARGE", 50.0)


def test_settle_refund_typical():
    # Deposit is greater than total, standard refund case
    result = settle(75.0, 100.0)
    assert result == ("REFUND", 25.0)


def test_settle_none_typical():
    # Total equals deposit, no charge or refund needed
    result = settle(100.0, 100.0)
    assert result == ("NONE", 0)


def test_settle_zero_total_and_deposit():
    # Both total and deposit are zero
    result = settle(0, 0)
    assert result == ("NONE", 0)


def test_settle_zero_total_positive_deposit():
    # Zero total with a deposit paid results in a full refund
    result = settle(0, 50.0)
    assert result == ("REFUND", 50.0)


def test_settle_positive_total_zero_deposit():
    # Positive total with zero deposit results in a full charge
    result = settle(120.50, 0)
    assert result == ("CHARGE", 120.50)


def test_settle_floating_point_precision_charge():
    # Check floating point arithmetic handling for charges
    result = settle(0.3, 0.1)
    # 0.3 - 0.1 in float might be 0.19999999999999998, but the tuple should match
    assert result[0] == "CHARGE"
    assert abs(result[1] - 0.2) < 1e-9


def test_settle_floating_point_precision_refund():
    # Check floating point arithmetic handling for refunds
    result = settle(0.1, 0.3)
    assert result[0] == "REFUND"
    assert abs(result[1] - 0.2) < 1e-9


def test_settle_negative_values():
    # Edge case where total or deposit might be negative (if applicable in domain logic)
    # total = -50, deposit = 0 -> amount_due = -50 -> REFUND 50
    result = settle(-50.0, 0.0)
    assert result == ("REFUND", 50.0)
