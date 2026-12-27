from target import valid_password


def test_valid_password_stable_case():
    password = "abcdefghi"
    expected_result = True
    result = valid_password(password)
    assert result == expected_result, f"Expected standard ASCII password of length nine to be valid, got {result}"


def test_valid_password_boundary_whitespace():
    password = "        ab"
    expected_result = True
    result = valid_password(password)
    assert result == expected_result, f"Expected password with preserved leading whitespace to be evaluated with full length, got {result}"


def test_valid_password_unicode_normalization():
    password = "\u006e\u0303"
    expected_result = False
    result = valid_password(password)
    assert result == expected_result, f"Expected normalized short password to fail minimum length constraint, got {result}"
