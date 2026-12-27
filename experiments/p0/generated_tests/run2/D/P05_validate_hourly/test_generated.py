from target import validate_hourly


def test_validate_hourly_boundary_exceeds_day():
    start_hour = 20
    hours = 5
    expected_result = False
    result = validate_hourly(start_hour, hours)
    assert result == expected_result, "Expected validation to fail when start_hour plus hours exceeds the twenty-four hour limit."


def test_validate_hourly_boundary_exact_day():
    start_hour = 20
    hours = 4
    expected_result = True
    result = validate_hourly(start_hour, hours)
    assert result == expected_result, "Expected validation to pass when start_hour plus hours equals exactly twenty-four."


def test_validate_hourly_stable_within_day():
    start_hour = 10
    hours = 5
    expected_result = True
    result = validate_hourly(start_hour, hours)
    assert result == expected_result, "Expected validation to pass when start_hour and hours are safely within daily limits."
