from target import validate_hourly


def test_validate_hourly_exceeds_24_hours_boundary():
    start_hour = 20
    hours = 5
    actual = validate_hourly(start_hour, hours)
    expected = False
    assert (
        actual == expected
    ), f"Expected {expected} for start_hour={start_hour} and hours={hours} exceeding 24 hours, but got {actual}"


def test_validate_hourly_within_operational_limits():
    start_hour = 10
    hours = 4
    actual = validate_hourly(start_hour, hours)
    expected = True
    assert (
        actual == expected
    ), f"Expected {expected} for valid start_hour={start_hour} and hours={hours}, but got {actual}"
