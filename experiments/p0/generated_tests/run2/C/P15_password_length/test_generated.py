from target import valid_password


def test_valid_password_boundary_too_short():
    short_password = "a" * 7
    is_valid = valid_password(short_password)
    expected_validity = False
    assert is_valid == expected_validity, f"Expected password of length 7 to be invalid, got {is_valid}"


def test_valid_password_boundary_exact_minimum():
    minimum_password = "a" * 8
    is_valid = valid_password(minimum_password)
    expected_validity = True
    assert is_valid == expected_validity, f"Expected password of length 8 to be valid, got {is_valid}"


def test_valid_password_stable_case_with_whitespace():
    password_with_whitespace = "   abcdefgh   "
    is_valid = valid_password(password_with_whitespace)
    expected_validity = True
    assert is_valid == expected_validity, f"Expected password with leading/trailing whitespace to be valid based on length, got {is_valid}"
