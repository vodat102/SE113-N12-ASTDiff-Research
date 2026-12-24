import unicodedata
from target import valid_password


def test_valid_password_nfc_normalization_contraction() -> bool:
    """Test that a password with decomposed characters is evaluated based on NFC character count.

    Raw length is 8 (e.g., 'a' + 7 combining accents, or 'e' + combining acute repeated),
    but normalizes to 1 character (e.g. 'é' repeated or similar contraction), or vice versa.
    Here, we test a password that is raw-length 7 but NFC-length 8 (expansion),
    or raw-length 9 (e.g., '1234567' + 'e' + combining accent) which normalizes to NFC length 8.
    OLD behavior checked raw length (9), NEW behavior checks NFC length (8).
    Wait, let's use: base password of 7 normal characters + 1 decomposed character (2 code points),
    giving a raw length of 9 (which would be valid under OLD if it stripped/counted raw, or invalid if <= 8).
    Let's take a password of raw length 8 containing one combining character: '123456' + 'e\u0301' (raw len 8).
    OLD behavior counted raw length = 8 (valid).
    NEW behavior normalizes to '123456é' (NFC length = 7).
    NFC length 7 is below the minimum length of 8, so NEW behavior returns False.
    This is a discriminating test failing on OLD (returns True) and passing on NEW (returns False).
    """
    decomposed_short_password = "123456e\u0301"
    expected_validity = False

    actual_validity = valid_password(decomposed_short_password)

    assert (
        actual_validity == expected_validity
    ), "Password failing NFC-normalized minimum length constraint was incorrectly validated."


def test_valid_password_unchanged_standard_string() -> bool:
    """Test standard password without whitespace or combining characters behaves identically."""
    standard_password = "StandardPassword123"
    expected_validity = True

    actual_validity = valid_password(standard_password)

    assert (
        actual_validity == expected_validity
    ), "Standard password validation failed unexpectedly."
