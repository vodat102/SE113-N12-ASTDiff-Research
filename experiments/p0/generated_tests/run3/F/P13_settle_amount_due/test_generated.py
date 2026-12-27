from target import settle


def test_settle_stable_case():
    total = 100
    deposit_paid = 40
    expected_result = ("CHARGE", 60)
    
    result = settle(total, deposit_paid)
    
    assert result == expected_result, f"Expected a charge status with the remaining balance, but got {result}"


def test_settle_boundary_exact_zero():
    total = 50
    deposit_paid = 50
    expected_result = ("NONE", 0)
    
    result = settle(total, deposit_paid)
    
    assert result == expected_result, f"Expected no action for exact zero balance, but got {result}"


def test_settle_boundary_precision_overpayment():
    total = 50
    deposit_paid = 50.01
    expected_result = ("REFUND", 0.01)
    
    result = settle(total, deposit_paid)
    
    assert result == expected_result, f"Expected a refund status for sub-cent overpayment, but got {result}"
