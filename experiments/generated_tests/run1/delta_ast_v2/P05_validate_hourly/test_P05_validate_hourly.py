from target import validate_hourly


def test_validate_hourly_exceeds_twenty_four_hours_returns_false():
    start_hour = 20
    hours = 5
    actual = validate_hourly(start_hour, hours)
    expected_validity = False
    assert (
        actual == expected_validity
    ), "A task extending past the 24-hour mark must be rejected."


def test_validate_hourly_fits_within_twenty_four_hours_returns_true():
    start_hour = 10
    hours = 5
    actual = validate_hourly(start_hour, hours)
    expected_validity = True
    assert (
        actual == expected_validity
    ), "A task fitting entirely within the 24-hour day must be accepted."
