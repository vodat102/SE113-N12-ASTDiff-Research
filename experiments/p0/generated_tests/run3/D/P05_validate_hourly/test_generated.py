from target import validate_hourly

def test_validate_hourly_exceeds_daily_limit_boundary():
    start_hour = 20
    hours = 5
    expected_is_valid = False
    result = validate_hourly(start_hour, hours)
    assert result == expected_is_valid, "A combination of start_hour and hours exceeding the 24-hour limit should be invalid."

def test_validate_hourly_within_daily_limit_boundary():
    start_hour = 20
    hours = 4
    expected_is_valid = True
    result = validate_hourly(start_hour, hours)
    assert result == expected_is_valid, "A combination of start_hour and hours exactly reaching the 24-hour limit should be valid."

def test_validate_hourly_stable_case():
    start_hour = 10
    hours = 3
    expected_is_valid = True
    result = validate_hourly(start_hour, hours)
    assert result == expected_is_valid, "A standard valid start_hour and duration well within limits should be valid."
