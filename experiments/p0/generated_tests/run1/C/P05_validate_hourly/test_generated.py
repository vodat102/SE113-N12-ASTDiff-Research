from target import validate_hourly


def test_validate_hourly_exceeds_day_boundary():
    start_hour = 20
    hours = 5
    expected_is_valid = False
    
    actual_is_valid = validate_hourly(start_hour, hours)
    
    assert actual_is_valid == expected_is_valid, f"Expected {expected_is_valid} when start hour plus hours exceeds day boundary, but got {actual_is_valid}"


def test_validate_hourly_exact_day_boundary():
    start_hour = 14
    hours = 10
    expected_is_valid = True
    
    actual_is_valid = validate_hourly(start_hour, hours)
    
    assert actual_is_valid == expected_is_valid, f"Expected {expected_is_valid} when start hour plus hours equals day boundary, but got {actual_is_valid}"


def test_validate_hourly_stable_case():
    start_hour = 10
    hours = 4
    expected_is_valid = True
    
    actual_is_valid = validate_hourly(start_hour, hours)
    
    assert actual_is_valid == expected_is_valid, f"Expected {expected_is_valid} for a stable valid range, but got {actual_is_valid}"
