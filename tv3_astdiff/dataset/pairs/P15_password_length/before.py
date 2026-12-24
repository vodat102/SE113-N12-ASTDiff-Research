def valid_password(password):
    n = len(password.strip())
    return 8 <= n <= 64
