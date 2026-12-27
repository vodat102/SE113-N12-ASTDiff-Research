from target import validate_hourly


def test_validate_hourly_stable_case():
    start_hour = 20
    hours = 3
    expected_result = True

    actual_result = validate_hourly(start_hour, hours)

    assert actual_result == expected_result, f"Expected {expected_result} for start_hour={start_hour} and hours={hours}, but got {actual_result}"


def test_validate_hourly_boundary_case():
    start_hour = 20
    hours = 5
    expected_result = False

    actual_result = validate_hourly(start_hour, hours)

    assert actual_result == expected_result, f"Expected {expected_result} for start_hour={start_hour} and hours={hours}, but got {actual_result}"


def test_validate_hourly_existing_boundary_case():
    start_hour = 24
    hours = 1
    expected_result = False

    actual_result = validate_hourly(start_hour, hours)

    assert actual_result == expected_result, f"Expected {expected_result} for start_hour={start_hour} and hours={hours}, but got {actual_result}"
