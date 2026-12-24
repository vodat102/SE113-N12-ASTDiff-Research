from datetime import date


def nights_between(check_in, check_out):
    return (date.fromisoformat(check_out) - date.fromisoformat(check_in)).days


def validate_nightly(check_in, check_out):
    """NIGHTLY stay: 1..30 nights (BR-03)."""
    nights = nights_between(check_in, check_out)
    if nights < 1 or nights > 30:
        return False
    return True
