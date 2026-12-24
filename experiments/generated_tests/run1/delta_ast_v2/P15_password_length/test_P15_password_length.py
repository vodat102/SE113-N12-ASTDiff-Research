import unicodedata
from target import valid_password


def test_valid_password_trailing_whitespace_counts_raw_length():
    """Discriminating test: A password of raw length 8 containing a trailing space
    (which would strip to length 7 and fail the old validation) must return True
    under the new implementation because raw unstripped length is used.
    """
    raw_password = "abcdefg "
    expected_is_valid = True

    actual_is_valid = valid_password(raw_password)

    assert actual_is_valid is expected_is_valid, (
        f"Password '{raw_password}' with raw length 8 should be valid "
        "because leading/trailing whitespace is preserved."
    )


def test_valid_password_unchanged_behavior_within_bounds():
    """Unchanged behavior test: A standard password whose unstripped NFC-normalized
    length is strictly within the valid range [8, 64] continues to return True.
    """
    standard_password = "SecurePassword123"
    expected_is_valid = True

    actual_is_valid = valid_password(standard_password)

    assert actual_is_valid is expected_is_valid, (
        f"Standard password '{standard_password}' within valid length bounds "
        "must evaluate to True."
    )
