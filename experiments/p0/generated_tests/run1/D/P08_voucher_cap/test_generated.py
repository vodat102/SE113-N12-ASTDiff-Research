from target import voucher_discount


def test_voucher_discount_percent_with_max_discount_capping():
    room_charge = 1000
    kind = "PERCENT"
    value = 50
    max_discount = 200

    actual = voucher_discount(room_charge, kind, value, max_discount=max_discount)

    expected_discount = 200
    assert actual == expected_discount, f"Expected percent discount to be capped by max_discount, got {actual}"


def test_voucher_discount_percent_boundary_max_discount_none():
    room_charge = 1000
    kind = "PERCENT"
    value = 10
    max_discount = None

    actual = voucher_discount(room_charge, kind, value, max_discount=max_discount)

    expected_discount = 100
    assert actual == expected_discount, f"Expected percent discount without max_discount to be calculated normally, got {actual}"


def test_voucher_discount_fixed_stable_case():
    room_charge = 500
    kind = "FIXED"
    value = 150
    max_discount = 50

    actual = voucher_discount(room_charge, kind, value, max_discount=max_discount)

    expected_discount = 150
    assert actual == expected_discount, f"Expected fixed discount to return value ignoring max_discount, got {actual}"
