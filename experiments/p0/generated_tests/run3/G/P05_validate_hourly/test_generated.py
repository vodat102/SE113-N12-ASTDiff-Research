from target import validate_hourly


def test_validate_hourly_stable():
    assert validate_hourly(20, 3) is True


def test_validate_hourly_boundary_over():
    assert validate_hourly(20, 5) is False


def test_validate_hourly_start_out_of_bounds():
    assert validate_hourly(24, 1) is False
