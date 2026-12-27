from target import calc_refund

def test_calc_refund_high_hours_stable_case():
    deposit_paid = 1000
    hours_left = 25
    expected_refund = 1000
    
    actual_refund = calc_refund(deposit_paid, hours_left)
    
    assert actual_refund == expected_refund, f"Expected {expected_refund} for {hours_left} hours left, but got {actual_refund}"


def test_calc_refund_boundary_case_twenty_four_hours():
    deposit_paid = 1000
    hours_left = 24
    expected_refund = 1000
    
    actual_refund = calc_refund(deposit_paid, hours_left)
    
    assert actual_refund == expected_refund, f"Expected {expected_refund} at 24-hour boundary, but got {actual_refund}"


def test_calc_refund_low_hours_zero_refund():
    deposit_paid = 1000
    hours_left = 5
    expected_refund = 0
    
    actual_refund = calc_refund(deposit_paid, hours_left)
    
    assert actual_refund == expected_refund, f"Expected {expected_refund} for {hours_left} hours left, but got {actual_refund}"
