from target import valid_password


def test_valid_password_stable():
    expected_valid_length = 12
    password = "a" * expected_valid_length
    result = valid_password(password)
    assert result is True, "Password with stable valid length should return True"


def test_valid_password_boundary_minimum():
    expected_min_length = 8
    password = "a" * expected_min_length
    result = valid_password(password)
    assert result is True, "Password at the minimum boundary length should return True"


def test_valid_password_boundary_too_short():
    expected_short_length = 7
    password = "a" * expected_short_length
    result = valid_password(password)
    assert result is False, "Password below the minimum boundary length should return False"
