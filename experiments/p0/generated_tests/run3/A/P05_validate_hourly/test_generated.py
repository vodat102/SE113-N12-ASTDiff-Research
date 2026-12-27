from target import validate_hourly


def test_validate_hourly_start_hour_below_minimum_returns_false():
    start_hour = 5
    hours = 5
    expected_result = False

    actual_result = validate_hourly(start_hour, hours)

    assert actual_result is expected_result, "Start hour below minimum should be invalid"


def test_validate_hourly_boundary_exact_max_end_hour_returns_true():
    start_hour = 20
    hours = 4
    expected_result = True

    actual_result = validate_hourly(start_hour, hours)

    assert actual_result is expected_result, "Start hour plus hours exactly at midnight boundary should be valid"


def test_validate_hourly_stable_valid_inputs_returns_true():
    start_hour = 10
    hours = 5
    expected_result = True

    actual_result = validate_hourly(start_hour, hours)

    assert actual_result is expected_result, "Standard valid start hour and duration should be valid"
