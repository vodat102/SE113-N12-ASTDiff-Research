import pytest
from target import valid_password


def test_password_too_short():
    """Test passwords that are strictly less than 8 characters."""
    assert valid_password("") is False
    assert valid_password("1234567") is False
    assert valid_password("a" * 7) is False


def test_password_minimum_boundary():
    """Test passwords that meet the exact minimum length of 8 characters."""
    assert valid_password("12345678") is True
    assert valid_password("a" * 8) is True


def test_password_typical_valid():
    """Test passwords with lengths well within the valid range (8 to 64)."""
    assert valid_password("Password123!") is True
    assert valid_password("thisisaverysecurepassword") is True
    assert valid_password("a" * 32) is True


def test_password_maximum_boundary():
    """Test passwords that meet the exact maximum length of 64 characters."""
    assert valid_password("a" * 64) is True


def test_password_too_long():
    """Test passwords that exceed the maximum length of 64 characters."""
    assert valid_password("a" * 65) is False
    assert valid_password("1" * 100) is False


def test_password_unicode_normalization():
    """Test that Unicode normalization (NFC) is correctly applied for length checks."""
    # é can be represented as a single character (NFC: \u00e9, len = 1) 
    # or as 'e' + combining acute accent (NFD: e\u0301, len = 2).
    # The function normalizes to NFC first, so the length should be evaluated based on the NFC form.
    
    # 8 NFC characters using precomposed accented characters
    nfc_pass = "é" * 8  # len is 8
    assert valid_password(nfc_pass) is True

    # 7 NFC characters (should fail)
    nfc_short = "é" * 7  # len is 7
    assert valid_password(nfc_short) is False
