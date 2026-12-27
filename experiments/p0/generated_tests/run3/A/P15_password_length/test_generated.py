from target import valid_password


def test_valid_password_too_short_boundary():
    expected_is_valid = False
    password = "a" * 7
    result = valid_password(password)
    assert result == expected_is_valid, "A password with length just below the minimum boundary should be invalid."


def test_valid_password_minimum_length_boundary():
    expected_is_valid = True
    password = "a" * 8
    result = valid_password(password)
    assert result == expected_is_valid, "A password with length exactly at the minimum boundary should be valid."


def test_valid_password_stable_case():
    expected_is_valid = True
    password = "SuperSecretPassword123"
    result = valid_password(password)
    assert result == expected_is_valid, "A password with a length comfortably within the valid range should be valid."
