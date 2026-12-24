from decimal import Decimal, ROUND_HALF_UP


def round_vnd(x):
    """HALF_UP to 1 VND."""
    return int(Decimal(x).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def voucher_discount(room_charge, kind, value, max_discount=None):
    if kind == "PERCENT":
        d = round_vnd(Decimal(room_charge) * Decimal(value) / 100)
    else:
        d = value
    return min(d, room_charge)
