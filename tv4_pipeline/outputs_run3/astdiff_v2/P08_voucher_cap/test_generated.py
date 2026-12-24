from target import voucher_discount


def test_voucher_discount_percent_exceeds_max_discount():
    # Mandatory Discriminating Test: Percentage discount exceeding max_discount is capped
    room_charge = 100000
    kind = "PERCENT"
    value = 20
    max_discount = 10000

    actual_discount = voucher_discount(
        room_charge=room_charge,
        kind=kind,
        value=value,
        max_discount=max_discount,
    )

    expected_discount = 10000
    assert (
        actual_discount == expected_discount
    ), "Percentage discount should be strictly capped by max_discount when it exceeds the threshold"


def test_voucher_discount_fixed_kind_ignores_max_discount():
    # Unchanged Behavior: Non-PERCENT (FIXED) vouchers ignore max_discount
    room_charge = 100000
    kind = "FIXED"
    value = 20000
    max_discount = 10000

    actual_discount = voucher_discount(
        room_charge=room_charge,
        kind=kind,
        value=value,
        max_discount=max_discount,
    )

    expected_discount = 20000
    assert (
        actual_discount == expected_discount
    ), "Fixed discount vouchers must ignore max_discount and return the full fixed value"
