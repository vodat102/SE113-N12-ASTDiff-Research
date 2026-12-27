from target import validate_hourly


def test_validate_hourly_exceeds_day_limit():
    start_hour = 20
    hours = 5
    expected_result = False
    
    actual_result = validate_hourly(start_hour, hours)
    
    assert actual_result == expected_result, "Expected validation to fail when start_hour plus hours exceeds twenty-four"


def test_validate_hourly_stable_valid_range():
    start_hour = 6
    hours = 1
    expected_result = True
    
    actual_result = validate_hourly(start_hour, hours)
    
    assert actual_result == expected_result, "Expected validation to succeed for valid start_hour and hours within limits"


def test_validate_hourly_boundary_exact_limit():
    start_hour = 20
    hours = 4
    expected_result = True
    
    actual_result = validate_hourly(start_hour, hours)
    
    assert actual_result == expected_result, "Expected validation to succeed when start_hour plus hours equals exactly twenty-four"
