import pytest
from target import valid_password


def test_password_preserves_leading_trailing_whitespace():
    """
    Verify that leading and trailing whitespace is no longer stripped.
    A password that is 8 characters of text with 2 spaces added (total length 10)
    should now be evaluated with its raw length, whereas the old behavior
    would strip the spaces and evaluate length as 8 (passing).
    Assuming the valid range is 8-64, a password like '  12345678  ' has raw length 12.
    Let's test a case where whitespace stripping made it pass, but raw length fails,
    or specifically that whitespace is counted.
    
    Old behavior: '  123456  ' (length 6 after strip) -> False.
    Wait, let's look at the contrast table:
    '  mypassword  ' -> len was evaluated on strip() (len 10), returning True.
    NEW behavior: whitespace is preserved, spaces count toward length.
    If a password has length 6 of actual chars and 4 spaces, total length is 10.
    Conversely, if a password is valid (e.g. 6 chars) and padded with spaces to 8,
    OLD stripped it to 6 (invalid < 8). NEW keeps spaces, total length 8 (valid >= 8).
    Let's test an exact boundary case where whitespace inclusion makes a short password reach the minimum length of 8.
    Raw password: '  123456  ' (6 characters + 4 spaces = 10 characters total).
    OLD behavior: stripped to '123456' (length 6), which is < 8, returning False.
    NEW behavior: preserves whitespace, length is 10, which is >= 8, returning True.
    """
    short_password_with_whitespace = "  123456  "
    
    result = valid_password(short_password_with_whitespace)
    
    assert result is True, (
        f"Expected password '{short_password_with_whitespace}' to return True under NEW behavior "
        "because whitespace is preserved and total length (10) meets the minimum requirement, "
        "whereas OLD behavior stripped whitespace and returned False."
    )


def test_password_unicode_normalization_nfc():
    """
    Verify that unnormalized strings with combining characters are normalized to NFC
    before length evaluation, ensuring consistent and accurate length calculation.
    Example: An unnormalized string whose raw character/byte length differs from its NFC form.
    """
    # 'e' (U+0065) + combining acute accent (U+0301) -> unnormalized length 2, NFC normalized 'é' (U+00E9) length 1.
    # If we have a password consisting of 7 normal chars plus this unnormalized sequence:
    # Unnormalized length might be 9, but NFC length is 8.
    # Let's test a boundary string where NFC normalization affects the outcome.
    unnormalized_boundary_password = "abcdefg" + "\u0065\u0301"  # 7 ASCII + 2 code points = 9 code points, but NFC is 'abcdefgé' (8 chars).
    
    result = valid_password(unnormalized_boundary_password)
    
    assert result is True, (
        f"Expected NFC-normalized length of 8 for '{unnormalized_boundary_password}' "
        "to satisfy the minimum length boundary of 8, whereas unnormalized length evaluation might fail."
    )


def test_unchanged_behavior_valid_nfc_password():
    """
    Verify that passwords whose NFC-normalized lengths fall strictly within the 
    8 to 64 character range continue to return True under the new implementation.
    """
    valid_standard_password = "securepassword123"
    
    result = valid_password(valid_standard_password)
    
    assert result is True, (
        f"Expected valid password '{valid_standard_password}' with length within bounds "
        "to return True as part of unchanged behavior."
    )


def test_unchanged_behavior_invalid_short_password():
    """
    Verify that passwords whose NFC-normalized lengths are below 8 continue to return False.
    """
    invalid_short_password = "short"
    
    result = valid_password(invalid_short_password)
    
    assert result is False, (
        f"Expected short password '{invalid_short_password}' below minimum length "
        "to return False as part of unchanged behavior."
    )
