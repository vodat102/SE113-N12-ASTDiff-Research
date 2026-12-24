def early_checkin_rate(hour, minute=0):
    """Surcharge (percent of one night) for early check-in, BR-10."""
    t = hour * 60 + minute  # minutes since midnight, business timezone
    if t >= 14 * 60:
        return 0
    elif t >= 12 * 60:
        return 30
    elif t >= 6 * 60:
        return 50
    else:
        return 100


def early_checkin_fee(nightly_rate, hour, minute=0):
    return nightly_rate * early_checkin_rate(hour, minute) // 100
