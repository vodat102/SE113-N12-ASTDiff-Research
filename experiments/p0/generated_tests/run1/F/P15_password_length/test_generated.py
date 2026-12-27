from target import valid_password


def test_valid_password_stable_normal_length():
    expected_result = True
    stable_password = "securepassword123"
    actual_result = valid_password(stable_password)
    assert actual_result == expected_result, f"Expected password of stable length to return {expected_result}, got {actual_result}"


def test_valid_password_boundary_whitespace_counted():
    expected_result = True
    # Length of "  1234567  " after NFC normalization is 11, which falls within [8, 64]
    boundary_password = "  1234567  "
    actual_result = valid_password(boundary_password)
    assert actual_result == expected_result, f"Expected boundary password with preserved whitespace to return {expected_result}, got {actual_result}"


def test_valid_password_boundary_too_short_after_normalization():
    expected_result = False
    # Length of "e\u0301" normalizes to 1, which is below the minimum length of 8
    boundary_password = "e\u0301"
    actual_result = valid_password(boundary_password)
    assert actual_result == expected_result, f"Expected boundary password too short after normalization to return {expected_result}, got {actual_result}"
