from target import valid_password


def test_valid_password_too_short_boundary():
    expected_is_valid = False
    password = "a" * 7
    result = valid_password(password)
    assert result == expected_is_valid, f"Expected password of length 7 to be invalid, got {result}"


def test_valid_password_minimum_length_boundary():
    expected_is_valid = True
    password = "a" * 8
    result = valid_password(password)
    assert result == expected_is_valid, f"Expected password of length 8 to be valid, got {result}"


def test_valid_password_stable_case():
    expected_is_valid = True
    password = "CorrectHorseBatteryStaple"
    result = valid_password(password)
    assert result == expected_is_valid, f"Expected standard length password to be valid, got {result}"
