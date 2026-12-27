from target import validate_hourly


def test_validate_hourly_boundary_exceeds_day():
    start_hour = 20
    hours = 5
    expected_validity = False
    assert (
        validate_hourly(start_hour, hours) == expected_validity
    ), "Hourly range exceeding the twenty-four hour limit should be invalid"


def test_validate_hourly_boundary_exact_day():
    start_hour = 14
    hours = 10
    expected_validity = True
    assert (
        validate_hourly(start_hour, hours) == expected_validity
    ), "Hourly range ending exactly at the twenty-four hour limit should be valid"


def test_validate_hourly_stable_case():
    start_hour = 10
    hours = 4
    expected_validity = True
    assert (
        validate_hourly(start_hour, hours) == expected_validity
    ), "Standard valid hourly range well within limits should be valid"
