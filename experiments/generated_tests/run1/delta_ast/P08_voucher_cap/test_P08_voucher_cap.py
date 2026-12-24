import pytest
from target import voucher_discount


def test_percent_voucher_exceeds_max_discount_is_capped():
    ROOM_CHARGE = 1000000
    VOUCHER_KIND = "PERCENT"
    DISCOUNT_PERCENT = 20
    MAX_DISCOUNT_LIMIT = 100000
    
    discount = voucher_discount(
        room_charge=ROOM_CHARGE,
        kind=VOUCHER_KIND,
        value=DISCOUNT_PERCENT,
        max_discount=MAX_DISCOUNT_LIMIT
    )
    
    assert discount == MAX_DISCOUNT_LIMIT, (
        f"Expected discount to be capped at {MAX_DISCOUNT_LIMIT}, but got {discount}"
    )


def test_percent_voucher_below_max_discount_remains_unchanged():
    ROOM_CHARGE = 1000000
    VOUCHER_KIND = "PERCENT"
    DISCOUNT_PERCENT = 5
    MAX_DISCOUNT_LIMIT = 100000
    EXPECTED_DISCOUNT = 50000
    
    discount = voucher_discount(
        room_charge=ROOM_CHARGE,
        kind=VOUCHER_KIND,
        value=DISCOUNT_PERCENT,
        max_discount=MAX_DISCOUNT_LIMIT
    )
    
    assert discount == EXPECTED_DISCOUNT, (
        f"Expected discount to be {EXPECTED_DISCOUNT}, but got {discount}"
    )


def test_fixed_voucher_ignores_max_discount():
    ROOM_CHARGE = 1000000
    VOUCHER_KIND = "FIXED"
    FIXED_VALUE = 200000
    MAX_DISCOUNT_LIMIT = 100000
    
    discount = voucher_discount(
        room_charge=ROOM_CHARGE,
        kind=VOUCHER_KIND,
        value=FIXED_VALUE,
        max_discount=MAX_DISCOUNT_LIMIT
    )
    
    assert discount == FIXED_VALUE, (
        f"Expected fixed discount of {FIXED_VALUE} to ignore max_discount and return full value, but got {discount}"
    )


def test_voucher_discount_cannot_exceed_room_charge():
    ROOM_CHARGE = 50000
    VOUCHER_KIND = "FIXED"
    FIXED_VALUE = 200000
    MAX_DISCOUNT_LIMIT = None
    
    discount = voucher_discount(
        room_charge=ROOM_CHARGE,
        kind=VOUCHER_KIND,
        value=FIXED_VALUE,
        max_discount=MAX_DISCOUNT_LIMIT
    )
    
    assert discount == ROOM_CHARGE, (
        f"Expected discount to be capped by room charge ({ROOM_CHARGE}), but got {discount}"
    )
