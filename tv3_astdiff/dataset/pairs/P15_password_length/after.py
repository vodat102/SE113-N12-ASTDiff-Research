import unicodedata


def valid_password(password):
    n = len(unicodedata.normalize("NFC", password))
    return 8 <= n <= 64
