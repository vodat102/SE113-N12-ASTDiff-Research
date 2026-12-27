from target import validate_hourly


def test_validate_hourly_exceeds_limit():
    assert validate_hourly(20, 5) is False


def test_validate_hourly_stable_case():
    assert validate_hourly(6, 1) is True


def test_validate_hourly_boundary_exceeds_limit_25():
    assert validate_hourly(22, 2) is False
