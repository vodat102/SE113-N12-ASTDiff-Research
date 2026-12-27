from target import validate_hourly


def test_validate_hourly_stable_case():
    start_hour = 20
    hours = 3
    expected_result = True

    actual_result = validate_hourly(start_hour, hours)

    assert actual_result == expected_result, "A schedule with a valid start and duration totaling less than 24 should be accepted."


def test_validate_hourly_boundary_case():
    start_hour = 20
    hours = 5
    expected_result = False

    actual_result = validate_hourly(start_hour, hours)

    assert actual_result == expected_result, "A schedule exceeding the 24-hour daily limit should be rejected."


def test_validate_hourly_start_hour_boundary():
    start_hour = 24
    hours = 1
    expected_result = False

    actual_result = validate_hourly(start_hour, hours)

    assert actual_result == expected_result, "A schedule with an invalid start hour should be rejected."
