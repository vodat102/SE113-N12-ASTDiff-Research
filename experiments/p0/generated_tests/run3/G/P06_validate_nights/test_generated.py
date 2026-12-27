from target import validate_nightly


def test_validate_nightly_stable():
    # Stable case: 28 nights is accepted by the current behavior
    assert validate_nightly("2023-01-01", "2023-01-29") is True


def test_validate_nightly_boundary_new_upper():
    # Boundary case: New upper bound of 30 nights is accepted under current behavior
    assert validate_nightly("2023-01-01", "2023-01-31") is True


def test_validate_nightly_boundary_exceeded():
    # Boundary case: 31 nights exceeds the 30-night limit and is rejected
    assert validate_nightly("2023-01-01", "2023-02-01") is False
