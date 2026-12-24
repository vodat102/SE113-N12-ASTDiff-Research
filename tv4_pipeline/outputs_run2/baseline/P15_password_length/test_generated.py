import pytest
from target import valid_password


def test_password_too_short():
    # Length 7 is below the minimum threshold of 8
    assert valid_password("1234567") is False


def test_password_minimum_length():
    # Length 8 is the exact minimum threshold
    assert valid_password("12345678") is True


def test_password_typical_valid():
    # Standard valid password length
    assert valid_password("MySecurePassword123!") is True


def test_password_maximum_length():
    # Length 64 is the exact maximum threshold
    assert valid_password("a" * 64) is True


def test_password_too_long():
    # Length 65 is above the maximum threshold of 64
    assert valid_password("a" * 65) is False


def test_password_empty():
    # Empty string should be invalid
    assert valid_password("") is False


@pytest.mark.parametrize(
    "pwd, expected",
    [
        ("café", False),  # Normalized length < 8 (4 characters)
        ("café1234", True),  # Normalized length 8
        ("café12345", True),  # Normalized length 9
    ],
)
def test_password_unicode_normalization(pwd, expected):
    # Test that characters with diacritics are correctly normalized (NFC) and counted
    assert valid_password(pwd) == expected
