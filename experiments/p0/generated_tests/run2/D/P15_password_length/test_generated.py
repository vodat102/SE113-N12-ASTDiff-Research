from target import valid_password


def test_valid_password_boundary_short():
    expected_validity = False
    short_password = "a" * 7
    result = valid_password(short_password)
    assert result == expected_validity, "A password shorter than eight characters must be invalid."


def test_valid_password_stable_length():
    expected_validity = True
    valid_length_password = "a" * 8
    result = valid_password(valid_length_password)
    assert result == expected_validity, "A password with exactly eight characters must be valid."


def test_valid_password_behavior_change_with_whitespace():
    expected_validity = False
    password_with_whitespace = "   " + ("a" * 8) + "   "
    result = valid_password(password_with_whitespace)
    assert result == expected_validity, "Whitespace must count towards the length instead of being stripped."
