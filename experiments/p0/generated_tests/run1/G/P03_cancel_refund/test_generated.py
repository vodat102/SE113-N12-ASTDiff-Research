from target import calc_refund

def test_calc_refund_modified_tier_mid():
    assert calc_refund(1000, 15) == 500

def test_calc_refund_boundary_lower():
    assert calc_refund(2000, 12) == 1000

def test_calc_refund_stable_high_tier():
    assert calc_refund(1000, 24) == 1000
