"""Unit tests for auth/security helpers."""

import pytest

from core.security import create_access_token, decode_token, hash_password, verify_password


@pytest.mark.unit
def test_password_hash_and_verify():
    hashed = hash_password("secret123")
    assert hashed != "secret123"
    assert verify_password("secret123", hashed) is True
    assert verify_password("wrong", hashed) is False


@pytest.mark.unit
def test_access_token_roundtrip():
    token = create_access_token({"sub": "42"})
    payload = decode_token(token)

    assert payload is not None
    assert payload["sub"] == "42"
    assert payload["type"] == "access"


@pytest.mark.unit
def test_decode_invalid_token_returns_none():
    assert decode_token("not-a-jwt") is None
