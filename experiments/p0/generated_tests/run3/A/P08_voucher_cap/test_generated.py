import pytest
from target import voucher_discount


def test_voucher_discount_percent_below_max():
    room_charge = 1000
    kind = "PERCENT"
    value = 10
    max_discount = 200
    expected_discount = 100

    actual_discount = voucher_discount(room_charge, kind, value, max_discount)

    assert actual_discount == expected_discount, "Should calculate the correct percentage discount when below the maximum limit"


def test_voucher_discount_percent_boundary_max():
    room_charge = 1000
    kind = "PERCENT"
    value = 50
    max_discount = 300
    expected_discount = 300

    actual_discount = voucher_discount(room_charge, kind, value, max_discount)

    assert actual_discount == expected_discount, "Should cap the percentage discount exactly at the maximum discount boundary"


def test_voucher_discount_fixed_exceeds_room_charge():
    room_charge = 500
    kind = "FIXED"
    value = 600
    max_discount = None
    expected_discount = 500

    actual_discount = voucher_discount(room_charge, kind, value, max_discount)

    assert actual_discount == expected_discount, "BR-43: should never exceed room charge even for fixed discounts"
