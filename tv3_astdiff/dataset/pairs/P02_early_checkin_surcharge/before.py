def early_checkin_rate(hour, minute=0):
    t = hour * 60 + minute
    if t >= 14 * 60:
        return 0
    elif t >= 12 * 60:
        return 30
    else:
        return 50


def early_checkin_fee(nightly_rate, hour, minute=0):
    return nightly_rate * early_checkin_rate(hour, minute) // 100
