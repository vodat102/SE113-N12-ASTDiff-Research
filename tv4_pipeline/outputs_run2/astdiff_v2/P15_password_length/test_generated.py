from target import valid_password


def test_valid_password_whitespace_preserved():
    # Target behavior contrast: A password with leading/trailing spaces that
    # would previously pass via stripped length should now fail due to full raw length.
    # Raw length is 12, which is outside the valid range [8, 64].
    password_with_spaces = "  password  "
    expected_validity = False
    
    actual_validity = valid_password(password_with_spaces)
    
    assert actual_validity == expected_validity, (
        f"Password '{password_with_spaces}' should be invalid because leading/trailing "
        "spaces are now included in the length check."
    )


def test_valid_password_standard_ascii_unchanged():
    # Unchanged behavior: Standard valid password without whitespace or combining chars.
    standard_password = "securepassword123"
    expected_validity = True
    
    actual_validity = valid_password(standard_password)
    
    assert actual_validity == expected_validity, (
        f"Standard password '{standard_password}' should remain valid under the new NFC and spacing rules."
    )
