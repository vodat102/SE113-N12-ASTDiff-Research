from target import validate_hourly


def test_validate_hourly_exceeds_twenty_four_limit():
    start_hour = 20
    hours = 5
    is_valid = validate_hourly(start_hour, hours)
    expected_valid = False
    assert (
        is_valid == expected_valid
    ), "Operating window exceeding the 24-hour limit must be invalid"


def test_validate_hourly_outside_start_hour_range():
    start_hour = 5
    hours = 2
    is_valid = validate_hourly(start_hour, hours)
    expected_valid = False
    assert (
        is_valid == expected_valid
    ), "Start hour strictly outside the allowed range must be invalid"
