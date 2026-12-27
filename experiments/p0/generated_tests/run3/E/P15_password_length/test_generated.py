from target import valid_password


def test_valid_password_stable_case():
    password = "abcdefghijkl"
    expected_is_valid = True
    actual = valid_password(password)
    assert (
        actual == expected_is_valid
    ), f"Expected standard ASCII password of length twelve to be valid, but got {actual}"


def test_valid_password_boundary_whitespace_case():
    password = "   abcdefgh   "
    expected_is_valid = False
    actual = valid_password(password)
    assert (
        actual == expected_is_valid
    ), f"Expected password with whitespace to fail validation because strip is no longer applied, but got {actual}"


def test_valid_password_boundary_unicode_normalization_case():
    decomposed_password = "e\u0301" * 8
    expected_is_valid = True
    actual = valid_password(decomposed_password)
    assert (
        actual == expected_is_valid
    ), f"Expected NFC normalized length of eight composed characters to be valid, but got {actual}"
