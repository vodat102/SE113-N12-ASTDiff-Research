from target import valid_password


def test_valid_password_stable_ascii():
    # Stable case: Standard ASCII string with no whitespace and within length bounds (9 chars)
    assert valid_password("abcdefghi") is True


def test_valid_password_boundary_whitespace():
    # Boundary case: Whitespace is now preserved in the length calculation rather than stripped.
    # A short password padded with spaces to meet the minimum length of 8.
    assert valid_password("   ab   ") is True


def test_valid_password_boundary_unicode_normalization():
    # Boundary case: Decomposed Unicode characters normalized via NFC.
    # 8 base characters ('a' * 8) combined with 8 combining tildes (len = 16 code points).
    # Normalized to NFC, they become 8 precomposed characters, satisfying the minimum length boundary of 8.
    decomposed_password = "".join(["a\u0303"] * 8)
    assert valid_password(decomposed_password) is True
