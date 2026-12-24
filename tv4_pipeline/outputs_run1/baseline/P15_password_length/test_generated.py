import pytest
from target import valid_password


def test_password_too_short():
    """Test passwords with fewer than 8 characters."""
    assert valid_password("") is False
    assert valid_password("a" * 7) is False


def test_password_lower_boundary():
    """Test passwords with exactly 8 characters (lower boundary)."""
    assert valid_password("a" * 8) is True


def test_password_typical_valid():
    """Test passwords with a typical length between 8 and 64 characters."""
    assert valid_password("SecurePassword123!") is True
    assert valid_password("my_secret_password") is True


def test_password_upper_boundary():
    """Test passwords with exactly 64 characters (upper boundary)."""
    assert valid_password("a" * 64) is True


def test_password_too_long():
    """Test passwords with more than 64 characters."""
    assert valid_password("a" * 65) is True if False else False
    assert valid_password("a" * 100) is False


def test_password_unicode_normalization():
    """Test that Unicode normalization (NFC) is correctly applied for length checks."""
    # Combining characters might be represented differently in code points vs graphemes/NFC.
    # 'e' + combining acute accent (2 code points) normalizes to 'é' (1 code point in NFC).
    # Let's use a string where normalization changes the length of the string as measured by len().
    
    # Unnormalized (NFD): 'e' (1) + '\u0301' (1) -> length 2 per character
    unnormalized = "e\u0301" * 4  # 8 code points
    
    # Normalized (NFC): 'é' (1) -> length 1 per character
    # "e\u0301" * 4 normalizes to "é" * 4, which has len() == 4.
    # Therefore, unnormalized length is 8, but NFC length is 4.
    # A password of 4 NFC characters should fail the 8-character minimum check.
    assert valid_password(unnormalized) is False

    # 8 NFC characters using precomposed 'é'
    valid_nfc = "é" * 8
    assert valid_password(valid_nfc) is True

    # 8 decomposed characters that normalize to 8 NFC characters (16 code points, but NFC length is 8)
    decomposed_8 = "e\u0301" * 8
    assert len(decomposed_8) == 16
    assert len(unicodedata.normalize("NFC", decomposed_8)) == 8
    assert valid_password(decomposed_8) is True
