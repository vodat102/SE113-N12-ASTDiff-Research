from decimal import Decimal, ROUND_HALF_UP


def round_vnd(x):
    """HALF_UP to 1 VND."""
    return int(Decimal(x).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def refund_percent(hours_left):
    if hours_left >= 24:
        return 100
    if hours_left >= 12:
        return 50
    return 0


def calc_refund(deposit_paid, hours_left):
    return round_vnd(Decimal(deposit_paid) * refund_percent(hours_left) / 100)
