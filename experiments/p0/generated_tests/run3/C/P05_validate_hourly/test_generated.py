from target import validate_hourly


def test_validate_hourly_exceeds_max_end_boundary():
    start_hour = 20
    hours = 5
    expected_validation_result = False

    actual_validation_result = validate_hourly(start_hour, hours)

    assert actual_validation_result == expected_validation_result, (
        f"Expected validate_hourly({start_hour}, {hours}) to return {expected_validation_result} "
        f"because the end hour exceeds the maximum allowed hour of twenty-four."
    )


def test_validate_hourly_valid_end_boundary():
    start_hour = 20
    hours = 4
    expected_validation_result = True

    actual_validation_result = validate_hourly(start_hour, hours)

    assert actual_validation_result == expected_validation_result, (
        f"Expected validate_hourly({start_hour}, {hours}) to return {expected_validation_result} "
        f"because the end hour exactly meets the maximum allowed hour of twenty-four."
    )


def test_validate_hourly_stable_case():
    start_hour = 10
    hours = 3
    expected_validation_result = True

    actual_validation_result = validate_hourly(start_hour, hours)

    assert actual_validation_result == expected_validation_result, (
        f"Expected validate_hourly({start_hour}, {hours}) to return {expected_validation_result} "
        f"because all parameters and the resulting end hour are well within valid limits."
    )
