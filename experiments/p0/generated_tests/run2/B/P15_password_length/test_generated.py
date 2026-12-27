from target import valid_password


def test_valid_password_boundary_too_short():
    short_password = "a" * 7
    expected_valid = False
    actual_valid = valid_password(short_password)
    assert actual_valid == expected_valid, "A password shorter than eight characters must be invalid."


def test_valid_password_boundary_minimum_length():
    min_password = "a" * 8
    expected_valid = True
    actual_valid = valid_password(min_password)
    assert actual_valid == expected_valid, "A password of exactly eight characters must be valid."


def test_valid_password_stable_typical_length():
    typical_password = "a" * 12
    expected_valid = True
    actual_valid = valid_password(typical_password)
    assert actual_valid == expected_valid, "A password well within the length bounds must be valid."
