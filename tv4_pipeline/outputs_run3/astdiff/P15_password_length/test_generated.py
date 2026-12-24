import pytest
from target import valid_password


@pytest.mark.parametrize(
    "password_input, expected_valid",
    [
        ("  123456  ", True),
        (" aB1!xyz ", True),
    ],
)
def test_valid_password_whitespace_handling(password_input, expected_valid):
    """Verify that leading/trailing spaces are preserved in length calculations rather than stripped."""
    is_valid = valid_password(password_input)
    assert is_valid == expected_valid, (
        f"Password '{password_input}' validation result {is_valid} does not match expected {expected_valid}."
        " Whitespace should be preserved in length evaluation under new NFC normalization."
    )


def test_valid_password_unicode_normalization():
    """Verify that strings with combining characters are normalized to NFC before length evaluation."""
    # 'e' (U+0065) + combining acute accent (U+0301) normalizes to 'é' (U+00E9) under NFC.
    # Unnormalized: 2 code points (fails if < 8). NFC normalized: 1 code point.
    # To test normalization expansion/contraction predictably, we use a string with combining marks 
    # where raw vs normalized code point count differs, padded to test length boundaries.
    unnormalized_short_with_combining = "e\u0301" * 4  # 8 raw code points, but normalizes to 4 characters (éééé)
    
    is_valid = valid_password(unnormalized_short_with_combining)
    # Under old behavior (raw code points), length 8 returned True. 
    # Under new behavior (NFC normalized), length 4 returns False.
    assert is_valid is False, (
        f"Unicode normalization test failed. Input length under NFC is less than 8, "
        f"but returned {is_valid} instead of False."
    )


@pytest.mark.parametrize(
    "password_input, expected_valid",
    [
        ("abcdefghij", True),
        ("short", False),
    ],
)
def test_valid_password_unchanged_behavior(password_input, expected_valid):
    """Verify standard length boundaries (8 to 64 characters) continue to behave correctly."""
    is_valid = valid_password(password_input)
    assert is_valid == expected_valid, (
        f"Standard password '{password_input}' returned {is_valid}, "
        f"violating the expected unchanged behavior of {expected_valid}."
    )
