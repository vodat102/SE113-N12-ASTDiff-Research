from datetime import date


def nights_between(check_in, check_out):
    return (date.fromisoformat(check_out) - date.fromisoformat(check_in)).days


def validate_nightly(check_in, check_out):
    nights = nights_between(check_in, check_out)
    if nights < 1 or nights > 28:
        return False
    return True
