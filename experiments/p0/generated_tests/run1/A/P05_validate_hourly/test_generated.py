from target import validate_hourly


def test_validate_hourly_start_hour_below_boundary():
    start_hour = 5
    hours = 2
    expected_is_valid = False
    
    actual_is_valid = validate_hourly(start_hour, hours)
    
    assert actual_is_valid == expected_is_valid, "Start hour below the lower limit should be invalid"


def test_validate_hourly_total_exceeds_day_boundary():
    start_hour = 20
    hours = 5
    expected_is_valid = False
    
    actual_is_valid = validate_hourly(start_hour, hours)
    
    assert actual_is_valid == expected_is_valid, "Start hour plus hours exceeding the twenty-four hour limit should be invalid"


def test_validate_hourly_stable_case():
    start_hour = 10
    hours = 4
    expected_is_valid = True
    
    actual_is_valid = validate_hourly(start_hour, hours)
    
    assert actual_is_valid == expected_is_valid, "Valid start hour and duration within limits should be valid"
