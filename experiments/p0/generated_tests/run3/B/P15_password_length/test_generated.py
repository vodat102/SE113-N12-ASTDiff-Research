from target import valid_password


def test_valid_password_boundary_lower():
    expected_valid_length_lower = 8
    password = "a" * expected_valid_length_lower
    result = valid_password(password)
    assert result is True, "Password with length exactly at the lower boundary should be valid"


def test_valid_password_boundary_upper():
    expected_valid_length_upper = 64
    password = "a" * expected_valid_length_upper
    result = valid_password(password)
    assert result is True, "Password with length exactly at the upper boundary should be valid"


def test_valid_password_stable_nfc_normalization():
    # Combining characters vs precomposed character normalize differently in length
    # under NFC normalization, but we test the current behavior of NFC length check.
    password = "Café" + "a" * 4
    result = valid_password(password)
    assert result is True, "Password with valid normalized length should be valid"
