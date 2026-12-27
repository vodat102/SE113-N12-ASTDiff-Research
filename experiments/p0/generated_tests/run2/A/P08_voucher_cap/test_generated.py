import pytest
from target import voucher_discount


def test_voucher_discount_percent_kind():
    room_charge = 1000
    kind = "PERCENT"
    value = 10
    expected_discount = 100

    actual_discount = voucher_discount(room_charge, kind, value)

    assert actual_discount == expected_discount, f"Expected PERCENT discount of {expected_discount}, but got {actual_discount}"


def test_voucher_discount_max_discount_boundary():
    room_charge = 1000
    kind = "PERCENT"
    value = 50
    max_discount = 200
    expected_discount = 200

    actual_discount = voucher_discount(room_charge, kind, value, max_discount=max_discount)

    assert actual_discount == expected_discount, f"Expected discount to be capped at max_discount of {expected_discount}, but got {actual_discount}"


def test_voucher_discount_exceeds_room_charge():
    room_charge = 150
    kind = "FIXED"
    value = 200
    expected_discount = 150

    actual_discount = voucher_discount(room_charge, kind, value)

    assert actual_discount == expected_discount, f"Expected discount to be capped at room_charge of {expected_discount}, but got {actual_discount}"
