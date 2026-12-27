from target import settle


def test_settle_charge_behavior():
    total_amount = 100
    deposit_amount = 40
    expected_status = "CHARGE"
    expected_amount = 60

    result = settle(total_amount, deposit_amount)

    assert result[0] == expected_status, "Should return CHARGE status when amount due is positive"
    assert result[1] == expected_amount, "Should return correct positive amount due"


def test_settle_boundary_behavior():
    total_amount = 50
    deposit_amount = 50
    expected_status = "NONE"
    expected_amount = 0

    result = settle(total_amount, deposit_amount)

    assert result[0] == expected_status, "Should return NONE status when amount due is zero"
    assert result[1] == expected_amount, "Should return zero amount when fully paid"


def test_settle_stable_behavior():
    total_amount = 30
    deposit_amount = 80
    expected_status = "REFUND"
    expected_amount = 50

    result = settle(total_amount, deposit_amount)

    assert result[0] == expected_status, "Should return REFUND status when deposit exceeds total"
    assert result[1] == expected_amount, "Should return correct positive refund amount"
