from target import validate_hourly


def test_validate_hourly_stable():
    assert validate_hourly(20, 3) is True


def test_validate_hourly_boundary_pass():
    assert validate_hourly(20, 4) is True


def test_validate_hourly_boundary_fail():
    assert validate_hourly(20, 5) is False
