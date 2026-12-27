from target import validate_hourly

def test_validate_hourly_exceeds_threshold():
    start_hour = 20
    hours = 5
    expected_output = False
    actual_output = validate_hourly(start_hour, hours)
    assert actual_output == expected_output, f"Expected {expected_output}, got {actual_output} when start_hour and hours sum exceeds 24"

def test_validate_hourly_boundary_threshold():
    start_hour = 20
    hours = 4
    expected_output = True
    actual_output = validate_hourly(start_hour, hours)
    assert actual_output == expected_output, f"Expected {expected_output}, got {actual_output} when start_hour and hours sum equals 24"

def test_validate_hourly_stable_case():
    start_hour = 10
    hours = 3
    expected_output = True
    actual_output = validate_hourly(start_hour, hours)
    assert actual_output == expected_output, f"Expected {expected_output}, got {actual_output} for valid within-bounds start_hour and hours"
