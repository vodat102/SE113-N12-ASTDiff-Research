from target import validate_hourly


def test_validate_hourly_exceeds_max_end_boundary():
    start_hour = 20
    hours = 5
    expected_validation_result = False

    actual_validation_result = validate_hourly(start_hour, hours)

    assert (
        actual_validation_result == expected_validation_result
    ), f"Expected validation result {expected_validation_result} for start_hour={start_hour} and hours={hours}, but got {actual_validation_result}"


def test_validate_hourly_exact_max_end_boundary():
    start_hour = 14
    hours = 10
    expected_validation_result = True

    actual_validation_result = validate_hourly(start_hour, hours)

    assert (
        actual_validation_result == expected_validation_result
    ), f"Expected validation result {expected_validation_result} for start_hour={start_hour} and hours={hours}, but got {actual_validation_result}"


def test_validate_hourly_stable_case():
    start_hour = 10
    hours = 4
    expected_validation_result = True

    actual_validation_result = validate_hourly(start_hour, hours)

    assert (
        actual_validation_result == expected_validation_result
    ), f"Expected validation result {expected_validation_result} for start_hour={start_hour} and hours={hours}, but got {actual_validation_result}"
