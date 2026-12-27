from target import validate_hourly


def test_validate_hourly_exceeds_limit():
    start_hour = 20
    hours = 5
    expected_result = False

    actual_result = validate_hourly(start_hour, hours)

    assert actual_result == expected_result, f"Expected {expected_result} when start_hour plus hours exceeds twenty-four, but got {actual_result}"


def test_validate_hourly_stable_case():
    start_hour = 6
    hours = 1
    expected_result = True

    actual_result = validate_hourly(start_hour, hours)

    assert actual_result == expected_result, f"Expected {expected_result} for a stable valid case, but got {actual_result}"


def test_validate_hourly_boundary_case():
    start_hour = 20
    hours = 4
    expected_result = True

    actual_result = validate_hourly(start_hour, hours)

    assert actual_result == expected_result, f"Expected {expected_result} when start_hour plus hours equals twenty-four, but got {actual_result}"
