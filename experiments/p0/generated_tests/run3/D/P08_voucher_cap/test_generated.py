from target import voucher_discount


def test_voucher_discount_percent_with_max_discount():
    room_charge = 1000
    kind = "PERCENT"
    value = 50
    max_discount = 300
    expected_discount = 300
    actual_discount = voucher_discount(room_charge, kind, value, max_discount)
    assert actual_discount == expected_discount, "Percent discount should be capped by max_discount."


def test_voucher_discount_percent_boundary_max_discount():
    room_charge = 1000
    kind = "PERCENT"
    value = 20
    max_discount = 200
    expected_discount = 200
    actual_discount = voucher_discount(room_charge, kind, value, max_discount)
    assert actual_discount == expected_discount, "Percent discount exactly equaling max_discount should remain max_discount."


def test_voucher_discount_percent_stable_no_max_discount():
    room_charge = 1000
    kind = "PERCENT"
    value = 20
    max_discount = None
    expected_discount = 200
    actual_discount = voucher_discount(room_charge, kind, value, max_discount)
    assert actual_discount == expected_discount, "Percent discount without max_discount should calculate normally."
