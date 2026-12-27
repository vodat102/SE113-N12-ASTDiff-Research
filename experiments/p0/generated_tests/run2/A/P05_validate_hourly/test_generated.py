from target import validate_hourly

def test_validate_hourly_start_hour_below_boundary():
    start_hour = 5
    hours = 5
    expected_validity = False
    actual_validity = validate_hourly(start_hour, hours)
    assert actual_validity == expected_validity, "Start hour below the lower boundary of six should be invalid"

def test_validate_hourly_exceeds_day_boundary():
    start_hour = 20
    hours = 6
    expected_validity = False
    actual_validity = validate_hourly(start_hour, hours)
    assert actual_validity == expected_validity, "Combination of start hour and hours exceeding twenty-four should be invalid"

def test_validate_hourly_stable_case():
    start_hour = 10
    hours = 4
    expected_validity = True
    actual_validity = validate_hourly(start_hour, hours)
    assert actual_validity == expected_validity, "Valid start hour and hours within limits should be valid"
