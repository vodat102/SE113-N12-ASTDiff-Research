import pytest
from target import valid_password


@pytest.mark.parametrize(
    "padded_password, expected_valid",
    [
        ("  123456  ", True),  # Raw length 10 (valid with spaces, would be length 6 and invalid if stripped)
    ],
)
def test_whitespace_padded_boundaries_preserved(padded_password, expected_valid):
    """Verify that leading and trailing spaces are preserved rather than stripped."""
    result = valid_password(padded_password)
    assert result is expected_valid, f"Expected password with preserved spaces to evaluate to {expected_valid}"


@pytest.mark.parametrize(
    "combining_password, expected_valid",
    [
        ("e" + "\u0301" * 10, True),  # Base character 'e' with 10 combining acute accents, normalizes to NFC correctly
    ],
)
def test_unicode_normalization_nfc_handling(combining_password, expected_valid):
    """Verify that passwords with combining characters are properly normalized using NFC for length calculation."""
    result = valid_password(combining_password)
    assert result is expected_valid, f"Expected password with combining characters to evaluate to {expected_valid}"


@pytest.mark.parametrize(
    "standard_password, expected_valid",
    [
        ("ValidPassword123", True),
        ("short", False),
    ],
)
def test_unchanged_behavior_length_bounds(standard_password, expected_valid):
    """Verify that standard passwords within or outside the length boundaries behave correctly under NFC."""
    result = valid_password(standard_password)
    assert result is expected_valid, f"Expected password length validation to be {expected_valid}"
