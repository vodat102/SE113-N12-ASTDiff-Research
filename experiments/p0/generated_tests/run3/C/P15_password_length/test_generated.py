from target import valid_password


def test_valid_password_boundary_too_short():
    short_password = "a" * 7
    is_valid = valid_password(short_password)
    expected_valid = False
    assert is_valid == expected_valid, "A password shorter than eight characters must be invalid."


def test_valid_password_boundary_minimum_length():
    min_password = "a" * 8
    is_valid = valid_password(min_password)
    expected_valid = True
    assert is_valid == expected_valid, "A password of exactly eight characters must be valid."


def test_valid_password_stable_case_with_whitespace():
    password_with_whitespace = "  abcdefgh  "
    is_valid = valid_password(password_with_whitespace)
    expected_valid = True
    assert is_valid == expected_valid, "Whitespace is no longer stripped, so this longer password remains valid."
