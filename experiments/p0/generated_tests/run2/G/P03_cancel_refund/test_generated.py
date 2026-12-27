from target import calc_refund


def test_calc_refund_mid_tier_boundary():
    # Boundary case: hours_left = 15 falls in the 12-to-23-hour window,
    # reflecting the current behavior where the mid-tier refund is 50%.
    assert calc_refund(1000, 15) == 500


def test_calc_refund_full_refund_stable():
    # Stable case: hours_left = 25 is in the full refund tier,
    # remaining unchanged with a 100% refund.
    assert calc_refund(1000, 25) == 1000


def test_calc_refund_no_refund_stable():
    # Stable case: hours_left = 5 is in the no refund tier,
    # remaining unchanged with a 0% refund.
    assert calc_refund(1000, 5) == 0
