from target import valid_password


def test_valid_password_stable_case():
    # A standard password length that is well within the 8-64 valid range
    assert valid_password("abcdefgh") is True


def test_valid_password_boundary_case_whitespace_counted():
    # Boundary test: "  1234567  " has raw length 11 (valid), 
    # whereas stripped length would be 7 (invalid).
    # Since whitespace is no longer stripped, the length is 11, making it valid.
    assert valid_password("  1234567  ") is True


def test_valid_password_normalization_combining_characters():
    # A password using combining characters that normalizes to a shorter length.
    # "e" + combining acute accent (2 code points) normalizes via NFC to "\u00e9" (1 code point).
    # Total length becomes 7 characters, which is below the minimum length of 8.
    assert valid_password("e\u0301123456") is False
