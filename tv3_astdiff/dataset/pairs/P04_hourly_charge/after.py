from decimal import Decimal, ROUND_HALF_UP


def round_vnd(x):
    """HALF_UP to 1 VND."""
    return int(Decimal(x).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def hourly_ratio(hours):
    # 1-3h: 30%; from hour 4: +10% per extra hour (4h=40%, ..., 10h=100%)
    if hours <= 3:
        return 30
    return 30 + 10 * (hours - 3)


def hourly_charge(nightly_rate, hours):
    return round_vnd(Decimal(nightly_rate) * hourly_ratio(hours) / 100)
