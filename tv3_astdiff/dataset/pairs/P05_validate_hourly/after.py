def validate_hourly(start_hour, hours):
    if start_hour < 6 or start_hour > 22:
        return False
    if hours < 1 or hours > 10:
        return False
    if start_hour + hours > 24:
        return False
    return True
