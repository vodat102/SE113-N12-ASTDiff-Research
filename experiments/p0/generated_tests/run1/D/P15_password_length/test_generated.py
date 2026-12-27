from target import valid_password


def test_valid_password_boundary_short():
    expected_validity = False
    short_password = "a" * 7
    result = valid_password(short_password)
    assert result == expected_validity, f"Expected password of length 7 to be invalid, got {result}"


def test_valid_password_stable_normal():
    expected_validity = True
    normal_password = "a" * 8
    result = valid_password(normal_password)
    assert result == expected_validity, f"Expected password of length 8 to be valid, got {result}"


def test_valid_password_normalization_behavior():
    # The new implementation uses unicodedata.normalize("NFC", password)
    # instead of stripping whitespace. A password with surrounding whitespace
    # that was previously shortened by strip() will now keep its whitespace length.
    expected_validity = True
    padded_password = " " + ("a" * 7) + " "  # Total length is 9
    result = valid_password(padded_password)
    assert result == expected_validity, f"Expected padded password of length 9 to be valid under NFC normalization, got {result}"
