from django.core import signing

SIGNED_TTL = 300  # seconds


def _signer():
    return signing.TimestampSigner(salt="files.download")


def sign_file(user_id, file_id, ttl=SIGNED_TTL):
    """Return a short-lived signed token binding ``user_id`` to ``file_id``."""
    return _signer().sign(f"{user_id}:{file_id}")


def verify_file_token(token, file_id):
    """Validate a signed token for a specific file.

    Returns the ``user_id`` it was issued to, or ``None`` when the token is
    missing, malformed, expired or was issued for a different file. Never raises.
    """
    if not token:
        return None
    try:
        value = _signer().unsign(token, max_age=SIGNED_TTL)
    except signing.BadSignature:
        return None

    try:
        user_id, token_file_id = value.split(":")
        token_file_id = int(token_file_id)
    except (ValueError, AttributeError):
        return None

    if token_file_id != int(file_id):
        return None
    try:
        return int(user_id)
    except (TypeError, ValueError):
        return None
