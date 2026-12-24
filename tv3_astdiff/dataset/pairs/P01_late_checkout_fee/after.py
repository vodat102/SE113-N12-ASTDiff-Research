def late_checkout_rate(hour, minute=0):
    t = hour * 60 + minute
    if t <= 12 * 60:
        return 0
    elif t <= 15 * 60:
        return 30
    elif t <= 18 * 60:
        return 50
    return 100


def late_checkout_fee(nightly_rate, hour, minute=0):
    return nightly_rate * late_checkout_rate(hour, minute) // 100
