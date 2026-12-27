from target import valid_password


def test_valid_password_boundary_whitespace_not_stripped():
    # Boundary case: spaces are no longer stripped, making a short password plus spaces valid
    password_input = "  1234567  "
    expected_is_valid = True
    result = valid_password(password_input)
    assert result == expected_is_valid, "Whitespace should be counted toward the password length instead of being stripped"


def test_valid_password_stable_valid_length():
    # Stable case: a standard password within the valid length bounds
    password_input = "securepassword"
    expected_is_valid = True
    result = valid_password(password_input)
    assert result == expected_is_valid, "A standard-length password should remain valid"


def test_valid_password_stable_too_short():
    # Stable case: a password that is strictly too short
    password_input = "short"
    expected_is_valid = False
    result = valid_password(password_input)
    assert result == expected_is_valid, "A password below the minimum length threshold should be invalid"
