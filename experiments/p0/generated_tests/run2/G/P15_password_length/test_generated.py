from target import valid_password


def test_valid_password_boundary_length_eight():
    # Boundary case: exactly 8 characters without whitespace evaluates to True
    assert valid_password("abcdefgh") is True


def test_valid_password_stable_valid():
    # Stable case: standard valid password within bounds evaluates to True
    assert valid_password("SecurePassword123") is True


def test_valid_password_whitespace_preservation():
    # Boundary/Behavior case: leading/trailing whitespace is now preserved in length 
    # calculation (length 12), returning True instead of stripping down to length 6.
    assert valid_password("   123456   ") is True
