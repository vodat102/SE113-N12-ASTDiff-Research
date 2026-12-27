from target import validate_nightly


def test_validate_nightly_stable():
    # Stable case: 28 nights (previously valid, remains valid)
    assert validate_nightly("2023-01-01", "2023-01-29") is True


def test_validate_nightly_boundary_new_upper():
    # Boundary case: New upper bound of 30 nights (previously invalid, now valid)
    assert validate_nightly("2023-01-01", "2023-01-31") is True


def test_validate_nightly_boundary_exceeded():
    # Boundary case: Exceeded new upper bound with 31 nights (remains invalid)
    assert validate_nightly("2023-01-01", "2023-02-01") is False
