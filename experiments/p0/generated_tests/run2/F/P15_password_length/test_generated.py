from target import valid_password


def test_valid_password_boundary_length_eight():
    expected_result = True
    password_input = "abcdefgh"
    result = valid_password(password_input)
    assert result == expected_result, f"Expected password of length eight to be valid, but got {result}"


def test_valid_password_whitespace_preserved_boundary():
    expected_result = True
    password_input = "   123456   "
    result = valid_password(password_input)
    assert result == expected_result, f"Expected raw length of whitespace-padded password to be validated, but got {result}"


def test_valid_password_unicode_normalization_nfc():
    expected_result = True
    password_input = "café1234"
    result = valid_password(password_input)
    assert result == expected_result, f"Expected normalized unicode password to be valid, but got {result}"
