from target import voucher_discount
import pytest


@pytest.mark.parametrize(
    "room_charge, kind, value, max_discount, expected",
    [
        (1000000, "PERCENT", 20, 100000, 100000),
        (1000000, "PERCENT", 20, 300000, 200000),
        (1000000, "FIXED", 150000, 100000, 150000),
    ],
)
def test_voucher_discount(room_charge, kind, value, max_discount, expected):
    assert voucher_discount(room_charge, kind, value, max_discount) == expected
