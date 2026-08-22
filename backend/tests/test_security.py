from datetime import timedelta
from uuid import uuid4

from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_password_hashing():
    raw_password = "SecurePassword123!"
    hashed = hash_password(raw_password)

    assert hashed != raw_password
    assert verify_password(raw_password, hashed) is True
    assert verify_password("WrongPassword123!", hashed) is False


def test_jwt_create_and_decode():
    user_id = str(uuid4())
    token = create_access_token(subject=user_id)

    payload = decode_access_token(token)
    assert payload is not None
    assert payload.get("sub") == user_id


def test_jwt_expired_token():
    user_id = str(uuid4())
    token = create_access_token(subject=user_id, expires_delta=timedelta(seconds=-10))

    payload = decode_access_token(token)
    assert payload is None


def test_jwt_invalid_token():
    payload = decode_access_token("invalid.jwt.token")
    assert payload is None
