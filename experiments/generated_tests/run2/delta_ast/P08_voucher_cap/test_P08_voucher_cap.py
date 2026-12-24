import pytest
from target import voucher_discount


def test_percent_voucher_capped_by_max_discount():
    ROOM_CHARGE = 100000
    VOUCHER_KIND = "PERCENT"
    VOUCHER_VALUE = 20
    MAX_ALLOWED_DISCOUNT = 15000

    discount = voucher_discount(
        room_charge=ROOM_CHARGE,
        kind=VOUCHER_KIND,
        value=VOUCHER_VALUE,
        max_discount=MAX_ALLOWED_DISCOUNT
    )

    assert discount == 15000, (
        f"Expected percentage discount to be capped at {MAX_ALLOWED_DISCOUNT}, "
        f"got {discount}"
    )


def test_percent_voucher_below_max_discount():
    ROOM_CHARGE = 100000
    VOUCHER_KIND = "PERCENT"
    VOUCHER_VALUE = 10
    MAX_ALLOWED_DISCOUNT = 15000

    discount = voucher_discount(
        room_charge=ROOM_CHARGE,
        kind=VOUCHER_KIND,
        value=VOUCHER_VALUE,
        max_discount=MAX_ALLOWED_DISCOUNT
    )

    assert discount == 10000, (
        f"Expected percentage discount of 10000 (below cap), got {discount}"
    )


def test_fixed_voucher_ignores_max_discount():
    ROOM_CHARGE = 100000
    VOUCHER_KIND = "FIXED"
    VOUCHER_VALUE = 20000
    MAX_ALLOWED_DISCOUNT = 15000

    discount = voucher_discount(
        room_charge=ROOM_CHARGE,
        kind=VOUCHER_KIND,
        value=VOUCHER_VALUE,
        max_discount=MAX_ALLOWED_DISCOUNT
    )

    assert discount == 20000, (
        f"Expected fixed voucher discount to ignore max_discount and return {VOUCHER_VALUE}, "
        f"got {discount}"
    )


def test_voucher_discount_without_max_discount():
    ROOM_CHARGE = 100000
    VOUCHER_KIND = "PERCENT"
    VOUCHER_VALUE = 20

    discount = voucher_discount(
        room_charge=ROOM_CHARGE,
        kind=VOUCHER_KIND,
        value=VOUCHER_VALUE,
        max_discount=None
    )

    assert discount == 20000, (
        f"Expected uncapped percentage discount to be 20000, got {discount}"
    )
